#!/usr/bin/env python3
"""push 前本地门禁：一键镜像 CI 检查，让「本地全绿 == CI 全绿」成为可依赖不变量。

动机（CR-0009）：commit message 等规范只在 CI（push 后）强制，本地验证常覆盖
"既有提交"而非"本次待 push 的 outgoing 提交"，导致本地全绿但 CI 失败，只能
改写历史修复。本脚本在 push 前对 outgoing range 与整个工作树跑与 CI 对齐的检查，
任一失败即非零退出，此时不得 push。

用法：
    python check_prepush.py [--repo 仓库根] [--base 基准引用] [--skip-tests]

基准引用解析顺序：当前分支 upstream -> origin/main -> main -> HEAD（单提交兜底）。
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent

# git hook（如 pre-push）会在环境中注入 GIT_DIR 等变量；若不净化，所有子进程
# （包括测试里在临时目录创建合成仓库的 git init）都会被重定向到真实仓库，
# 轻则测试误败，重则污染真实仓库 refs/config（本项目实际发生过）。
# 只保留网络/认证类变量，其余 GIT_* 一律不传给子进程。
_GIT_ENV_KEEP_PREFIXES = ("GIT_SSH", "GIT_ASKPASS", "GIT_EXEC_PATH")


def sanitized_env() -> dict[str, str]:
    env = {}
    for key, value in os.environ.items():
        if key.startswith("GIT_") and not key.startswith(_GIT_ENV_KEEP_PREFIXES):
            continue
        env[key] = value
    return env


def configure_console_output() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            reconfigure(errors="replace")
        except (OSError, ValueError):
            pass


def run(cmd: list[str], cwd: Path) -> tuple[int, str]:
    proc = subprocess.run(
        cmd, cwd=str(cwd), text=True, encoding="utf-8", errors="replace",
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        env=sanitized_env(),
    )
    return proc.returncode, proc.stdout or ""


def git(repo: Path, *args: str) -> tuple[int, str]:
    return run(["git", *args], repo)


def resolve_base(repo: Path) -> str | None:
    """outgoing range 基准：upstream > origin/main > main。无基准时 None（检查 HEAD）。"""
    code, out = git(repo, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}")
    if code == 0 and out.strip():
        return out.strip()
    for cand in ("origin/main", "main"):
        code, _ = git(repo, "rev-parse", "--verify", cand)
        if code == 0:
            return cand
    return None


def main() -> int:
    configure_console_output()
    parser = argparse.ArgumentParser(description="push 前本地门禁（镜像 CI）")
    parser.add_argument("--repo", default=".", help="仓库根目录")
    parser.add_argument("--base", default=None, help="outgoing range 基准引用（默认自动解析）")
    parser.add_argument("--skip-tests", action="store_true", help="跳过行为测试（其余照跑）")
    parser.add_argument("--mode", choices=("local", "ci"), default="local", help="运行环境模式；CI 平台差异必须显式传入")
    parser.add_argument("--allow-https-remote", action="append", default=[], help="CI-only 等显式批准的 HTTP(S) remote 例外名")
    parser.add_argument("--single-commit", action="store_true", help="无 diff base 时只检查 HEAD 单个提交")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    scripts = SCRIPT_DIR
    failures: list[str] = []

    def check(name: str, cmd: list[str], cwd: Path | None = None) -> None:
        code, out = run(cmd, cwd or repo)
        status = "OK" if code == 0 else "FAIL"
        print(f"[{status}] {name}")
        if code != 0:
            failures.append(name)
            tail = "\n".join(out.splitlines()[-8:])
            print(f"      输出尾部: {tail}")

    base = args.base or resolve_base(repo)
    n = "?"
    if base:
        code, out = git(repo, "rev-list", "--count", f"{base}..HEAD")
        n = out.strip() if code == 0 else "?"
        print(f"outgoing range: {base}..HEAD（{n} 个待 push 提交，mode={args.mode}）")
        rng = f"{base}..HEAD"
        whitespace_rng = f"{base}...HEAD"
    else:
        print(f"警告：无 upstream/main 基准，仅检查 HEAD 单个提交（mode={args.mode}）")
        rng = "HEAD"
        whitespace_rng = "HEAD...HEAD" if not args.single_commit else None

    py = sys.executable
    if base and n == "0":
        print("[OK] commit messages（outgoing range）：0 个待 push 提交，无需检查")
    else:
        check("commit messages（outgoing range）",
              [py, str(scripts / "check_commit_messages.py"), "--git-range", rng, "--repo", str(repo)])
    if whitespace_rng:
        check("diff whitespace", ["git", "diff", "--check", whitespace_rng])
    else:
        print("[OK] diff whitespace（无 diff base，跳过）")
    check("secrets scan", [py, str(scripts / "check_secrets.py"), str(repo)])
    compile_inputs = sorted(scripts.glob("*.py")) + sorted((repo / "tests").glob("test_*.py"))
    check("python compile", [py, "-m", "py_compile"] + [str(p) for p in compile_inputs])
    check("markdown links",
          [py, str(scripts / "check_markdown_links.py"), str(repo), "--exclude", "skill/agents-md-authoring/assets/**"])
    check("templates", [py, str(scripts / "validate_templates.py")])
    check("doc authority",
          [py, str(scripts / "check_doc_authority.py"), "--root", str(repo), "--registry", str(repo / "docs" / "authority-registry.json")])
    git_policy_cmd = [py, str(scripts / "check_git_policy.py"), "--repo-root", str(repo)]
    for remote_name in args.allow_https_remote:
        git_policy_cmd += ["--allow-https-remote", remote_name]
    check("git policy", git_policy_cmd)
    if (repo / "VERSION").exists():
        check("version", [py, str(scripts / "check_version.py"), "--repo-root", str(repo)])
    if (SKILL_DIR / "governance-contract.json").exists():
        check("governance contract", [py, str(scripts / "validate_governance_contract.py")])
    check("project status 活状态语义", [py, str(scripts / "check_project_status.py"), "--file", str(repo / "docs" / "PROJECT_STATUS.md"), "--require-sections"])
    if (repo / "docs" / "DECISIONS.md").exists():
        lifecycle_cmd = [
            py, str(scripts / "check_doc_lifecycle.py"), "--root", str(repo), "--cr-format-start", "0031",
            "--inbox-dir", "inbox", "--retained-inputs-dir", "retained-inputs",
        ]
        if base:
            lifecycle_cmd += ["--inbox-history-range", f"{base}..HEAD"]
        check("doc lifecycle", lifecycle_cmd)
    if base:
        check("agents mutation guard",
              [py, str(scripts / "check_agents_mutation.py"), "--repo-root", str(repo), "--base-ref", base])
    if not args.skip_tests:
        for test_file in sorted((repo / "tests").glob("test_*.py")):
            check(f"tests/{test_file.name}", [py, str(test_file)])

    if failures:
        print(f"\n门禁失败 {len(failures)} 项：{', '.join(failures)}。不得 push；修复后重跑本脚本。")
        return 1
    print("\npre-push 门禁全部通过；本地状态与 CI 对齐，可以 push。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
