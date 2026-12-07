#!/usr/bin/env python3
"""现场查询外部可变状态：本地 HEAD、远端分支 SHA、GitHub Actions/Checks 入口与最新 run。

只读：不写回仓库、不修改任何文件。CI/远端状态的权威在仓库之外，本脚本用于在会话开始或
push/merge/release/安装前现场派生事实，而不是把结果静态写入 PROJECT_STATUS。

token 边界：--check-actions 如需认证，只从运行环境变量 GITHUB_TOKEN/GH_TOKEN 读取；
token 绝不打印、绝不入库。匿名查询可能被平台限流或拒绝（如 403），此时如实报告不可用。
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from _console_output import configure_stdio_utf8

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

try:
    import check_git_policy
except ImportError:  # pragma: no cover - 脚本被单独复制使用时允许缺省
    check_git_policy = None

API_TIMEOUT = 10


def resolve_github_host(host: str, ssh_config: Path | None) -> str:
    """把 SSH alias 解析为 HostName；无法解析时返回原 host。只读 OpenSSH config，不读取私钥。"""
    if check_git_policy is None:
        return host
    candidates: list[Path] = []
    if ssh_config is not None:
        candidates.append(ssh_config)
    else:
        default_config = Path.home() / ".ssh" / "config"
        if default_config.exists():
            candidates.append(default_config)
    for config_path in candidates:
        if not config_path.exists():
            continue
        try:
            blocks = check_git_policy.parse_ssh_config_file(config_path)
        except OSError:
            continue
        resolved = check_git_policy.hostname_for_alias(blocks, host)
        if resolved:
            return resolved
    return host


def run_git(repo_root: Path, *args: str) -> tuple[int, str]:
    proc = subprocess.run(
        ["git", *args],
        cwd=repo_root,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    output = (proc.stdout or "").strip()
    if proc.returncode != 0:
        output = (output + " " + (proc.stderr or "").strip()).strip()
    return proc.returncode, output


def parse_github_slug(remote_url: str, host_resolver=None) -> str | None:
    """从 SSH/HTTPS GitHub remote URL 解析 owner/repo；非 GitHub 或无法解析返回 None。

    host_resolver：可选 callable，把 SSH alias 解析为真实 HostName（只读 OpenSSH config）。
    """
    url = remote_url.strip()
    host = ""
    path = ""
    if url.startswith("git@"):
        host, sep, path = url[4:].partition(":")
        if not sep:
            return None
    elif url.startswith("https://") or url.startswith("http://"):
        without_scheme = url.split("://", 1)[1]
        host, sep, path = without_scheme.partition("/")
        if not sep:
            return None
        host = host.split("@")[-1]
    elif "://" in url:
        # ssh://git@host/owner/repo.git 等形式
        without_scheme = url.split("://", 1)[1]
        host, sep, path = without_scheme.partition("/")
        host = host.split("@")[-1]
    else:
        return None
    if host_resolver is not None:
        host = host_resolver(host)
    if not host.endswith("github.com") and host != "github.com":
        return None
    if path.endswith(".git"):
        path = path[:-4]
    parts = [part for part in path.split("/") if part]
    if len(parts) != 2:
        return None
    return "/".join(parts)


def query_latest_actions_run(slug: str, branch: str, token: str | None) -> tuple[str, str]:
    """查询 GitHub Actions 最新 run。返回 (状态摘要, 说明)。不打印 token。"""
    url = f"https://api.github.com/repos/{slug}/actions/runs?per_page=1&branch={branch}"
    request = urllib.request.Request(url)
    request.add_header("Accept", "application/vnd.github+json")
    request.add_header("User-Agent", "agents-md-authoring-external-status-check")
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(request, timeout=API_TIMEOUT) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return "unavailable", f"GitHub API 返回 HTTP {exc.code}（匿名查询可能被限流或拒绝；这不证明 CI 状态）"
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return "unavailable", f"GitHub API 查询失败：{type(exc).__name__}（网络/超时；这不证明 CI 状态）"

    runs = payload.get("workflow_runs") or []
    if not runs:
        return "no-runs", f"分支 {branch} 上没有查询到 workflow run"
    run = runs[0]
    summary = (
        f"run {run.get('id')}: status={run.get('status')} conclusion={run.get('conclusion')} "
        f"event={run.get('event')} created_at={run.get('created_at')}"
    )
    return "ok", summary


def main() -> int:
    configure_stdio_utf8()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", default=".", help="git 仓库根目录")
    parser.add_argument("--remote", default="origin", help="远端名")
    parser.add_argument("--branch", default="main", help="核对的远端分支")
    parser.add_argument("--offline", action="store_true", help="跳过一切网络查询，只输出本地派生事实")
    parser.add_argument("--check-actions", action="store_true", help="尝试查询 GitHub Actions 最新 run（只读）")
    parser.add_argument("--ssh-config", default=None, help="OpenSSH config 路径（用于解析 SSH alias）；默认 ~/.ssh/config")
    parser.add_argument("--slug", default=None, help="显式指定 GitHub owner/repo，跳过从 remote URL 解析")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    code, output = run_git(repo_root, "rev-parse", "--is-inside-work-tree")
    if code != 0 or output.strip() != "true":
        print(f"不是 git 工作树：{repo_root}", file=sys.stderr)
        return 2

    print("== 本地派生事实（现场查询结果，不代表查询后仍然有效）==")
    code, head = run_git(repo_root, "rev-parse", "HEAD")
    print(f"local HEAD: {head if code == 0 else '无法解析'}")
    code, branch = run_git(repo_root, "rev-parse", "--abbrev-ref", "HEAD")
    print(f"local branch: {branch if code == 0 else '无法解析'}")

    code, remote_url = run_git(repo_root, "remote", "get-url", args.remote)
    if code != 0:
        print(f"remote {args.remote}: 未配置")
        remote_url = ""
    else:
        print(f"remote {args.remote} url: {remote_url}")

    if args.offline:
        print(f"remote {args.remote}/{args.branch}: 跳过（--offline）")
    else:
        code, ls_output = run_git(repo_root, "ls-remote", args.remote, f"refs/heads/{args.branch}")
        if code != 0:
            print(f"remote {args.remote}/{args.branch}: 查询失败（网络/认证/远端不存在；这不证明远端状态）")
        elif not ls_output:
            print(f"remote {args.remote}/{args.branch}: 远端无此分支")
        else:
            remote_sha = ls_output.split()[0]
            print(f"remote {args.remote}/{args.branch}: {remote_sha}")
            if head and remote_sha:
                if remote_sha == head:
                    print("sync: local HEAD 与远端分支一致")
                else:
                    print("sync: local HEAD 与远端分支不一致（ahead/behind/diverged 需进一步用 merge-base 判断）")

    ssh_config = Path(args.ssh_config) if args.ssh_config else None

    def resolver(host: str) -> str:
        return resolve_github_host(host, ssh_config)

    if args.slug:
        slug = args.slug
    elif remote_url:
        slug = parse_github_slug(remote_url, host_resolver=resolver)
    else:
        slug = None
    if slug:
        print(f"actions 入口: https://github.com/{slug}/actions")
        print(f"commit checks 入口: https://github.com/{slug}/commits/{args.branch}")
    elif remote_url:
        print("actions 入口: 无法从 remote URL 可靠解析 GitHub owner/repo（SSH alias 或非 GitHub）；请按平台实际地址查询")

    if args.check_actions:
        if not slug:
            print("actions 最新 run: 跳过（无法解析 GitHub slug）")
        else:
            token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
            status, detail = query_latest_actions_run(slug, args.branch, token)
            auth_note = "使用环境 token" if token else "匿名查询"
            print(f"actions 最新 run（{auth_note}）: [{status}] {detail}")
    else:
        print("actions 最新 run: 未查询（需要 --check-actions；权威页面见上方入口）")

    print("\n提醒：以上是会话当次的现场事实；不得原样写回 PROJECT_STATUS 充当实时状态。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
