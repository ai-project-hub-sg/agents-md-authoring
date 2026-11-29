#!/usr/bin/env python3
"""本仓库 reference scripts 的轻量行为测试；仅使用临时目录，不影响真实仓库。"""

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skill" / "agents-md-authoring" / "scripts"


def load_module(name: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {name}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def script_env() -> dict[str, str]:
    env = os.environ.copy()
    for key in list(env):
        if key.startswith("GITHUB_"):
            env.pop(key)
    return env


def run_script(name: str, *args: str) -> subprocess.CompletedProcess[str]:
    env = script_env()
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(
        [sys.executable, str(SCRIPTS / name), *args],
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )


def run_script_bytes(name: str, payload: bytes, *args: str) -> subprocess.CompletedProcess[str]:
    env = script_env()
    env.pop("PYTHONIOENCODING", None)
    proc = subprocess.run(
        [sys.executable, str(SCRIPTS / name), *args],
        input=payload,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    return subprocess.CompletedProcess(
        proc.args,
        proc.returncode,
        proc.stdout.decode("utf-8", errors="replace"),
        "",
    )


class CommitMessageEncodingTests(unittest.TestCase):
    message = (
        "fix(commit): 修复中文提交信息编码\n"
        "\n"
        "修复 Windows 管道输入 UTF-8 中文时被按本地编码读取的问题，确保验证行可以识别。\n"
        "\n"
        "验证：python tests/test_reference_scripts.py 通过。\n"
    )

    def test_decode_utf8_before_locale_fallback(self) -> None:
        module = load_module("check_commit_messages")
        self.assertEqual(module.decode_stdin_bytes(self.message.encode("utf-8"), ["gbk"]), self.message)
        self.assertEqual(module.decode_stdin_bytes(self.message.encode("utf-8-sig"), ["gbk"]), self.message)

    def test_gbk_fallback_and_stdin_bytes(self) -> None:
        module = load_module("check_commit_messages")
        self.assertEqual(module.decode_stdin_bytes(self.message.encode("gbk"), ["gbk"]), self.message)
        for payload in (self.message.encode("utf-8"), self.message.encode("gbk")):
            result = run_script_bytes("check_commit_messages.py", payload, "--stdin")
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("[OK]", result.stdout)
        invalid = run_script_bytes("check_commit_messages.py", "fix: bad\n".encode("utf-8"), "--stdin")
        self.assertEqual(invalid.returncode, 1)
        self.assertIn("缺少必填的 `验证：` 行", invalid.stdout)


class MainPrGateTests(unittest.TestCase):
    def test_repo_slug_and_blocking_filter(self) -> None:
        module = load_module("check_main_pr_gate")
        self.assertEqual(module.parse_repo_slug("git@github-ai:ai-project-hub-sg/agents-md-authoring.git"), "ai-project-hub-sg/agents-md-authoring")
        self.assertEqual(module.parse_repo_slug("git@github.com:owner/repo.git"), "owner/repo")
        self.assertEqual(module.parse_repo_slug("https://github.com/owner/repo.git"), "owner/repo")
        pulls = [
            {"number": 1, "title": "own", "base": {"ref": "main"}, "head": {"ref": "feat/x", "repo": {"full_name": "o/r"}}},
            {"number": 2, "title": "other main", "base": {"ref": "main"}, "head": {"ref": "fix/y", "repo": {"full_name": "o/r"}}},
            {"number": 3, "title": "feature child", "base": {"ref": "feat/x"}, "head": {"ref": "task/z", "repo": {"full_name": "o/r"}}},
        ]
        blocking = module.blocking_main_prs(pulls, "feat/x", "o/r", "main")
        self.assertEqual(len(blocking), 1)
        self.assertIn("#2", blocking[0])


class VersionCheckerTests(unittest.TestCase):
    def test_valid_invalid_and_tag_consistency(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "VERSION").write_text("0.1.0-dev\n", encoding="utf-8")
            self.assertEqual(run_script("check_version.py", "--repo-root", str(root)).returncode, 0)
            dev_tag = run_script("check_version.py", "--repo-root", str(root), "--tag", "v0.1.0")
            self.assertEqual(dev_tag.returncode, 1)

            (root / "VERSION").write_text("0.1.0\n", encoding="utf-8")
            ok_tag = run_script("check_version.py", "--repo-root", str(root), "--tag", "v0.1.0", "--require-release")
            self.assertEqual(ok_tag.returncode, 0)

            (root / "VERSION").write_text("1.0\n", encoding="utf-8")
            invalid = run_script("check_version.py", "--repo-root", str(root))
            self.assertEqual(invalid.returncode, 1)


class BranchOwnershipTests(unittest.TestCase):
    def git(self, root: Path, *args: str) -> None:
        subprocess.run(["git", *args], cwd=root, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def commit_all(self, root: Path, message: str) -> None:
        self.git(root, "add", ".")
        subprocess.run(
            ["git", "-c", "user.name=test", "-c", "user.email=test@example.com", "commit", "-m", message],
            cwd=root,
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    @mock.patch.dict(os.environ, {"GITHUB_REF_NAME": "main", "GITHUB_HEAD_REF": "", "GITHUB_BASE_REF": ""})
    def test_ownership_and_freshness(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.git(root, "init", "-b", "main")
            (root / "docs").mkdir()
            (root / "docs" / "branch-ownership.json").write_text(
                '{"version":1,"branches":{"feat/x":{"status":"active","write":["src/**"]}},"exceptions":[]}\n',
                encoding="utf-8",
            )
            self.commit_all(root, "init")
            self.git(root, "checkout", "-b", "feat/x")
            (root / "src").mkdir()
            (root / "src" / "a.txt").write_text("x\n", encoding="utf-8")
            self.commit_all(root, "feature work")

            ok = run_script("check_branch_ownership.py", "--repo-root", str(root))
            self.assertEqual(ok.returncode, 0, ok.stdout)

            (root / "other.txt").write_text("outside\n", encoding="utf-8")
            self.commit_all(root, "outside ownership")
            outside = run_script("check_branch_ownership.py", "--repo-root", str(root))
            self.assertEqual(outside.returncode, 1)
            self.assertIn("不在已登记 feature ownership", outside.stdout)

            self.git(root, "checkout", "main")
            (root / "main.txt").write_text("main moved\n", encoding="utf-8")
            self.commit_all(root, "main moved")
            self.git(root, "checkout", "feat/x")
            stale = run_script("check_branch_ownership.py", "--repo-root", str(root))
            self.assertEqual(stale.returncode, 1)
            self.assertIn("不是 HEAD 的 ancestor", stale.stdout)


class GitPolicyTests(unittest.TestCase):
    def git(self, root: Path, *args: str) -> None:
        subprocess.run(["git", *args], cwd=root, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def make_repo(self, root: Path) -> None:
        root.mkdir(parents=True, exist_ok=True)
        self.git(root, "init", "-b", "main")

    def run_policy(self, root: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return run_script("check_git_policy.py", "--repo-root", str(root), *args)

    def test_parse_remote_url(self) -> None:
        module = load_module("check_git_policy")
        self.assertEqual(module.parse_remote_url("git@github-ai:owner/repo.git").scheme, "ssh")
        self.assertEqual(module.parse_remote_url("git@github-ai:owner/repo.git").host, "github-ai")
        self.assertEqual(module.parse_remote_url("ssh://git@github.com/owner/repo.git").host, "github.com")
        https = module.parse_remote_url("https://github.com/owner/repo.git")
        self.assertEqual(https.scheme, "https")
        self.assertIsNone(https.username)
        token = module.parse_remote_url("https://token@github.com/owner/repo.git")
        self.assertEqual(token.username, "token")

    def test_ssh_remote_and_alias_resolution(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "repo"
            self.make_repo(root)

            no_remote = self.run_policy(root)
            self.assertEqual(no_remote.returncode, 0, no_remote.stdout)

            self.git(root, "remote", "add", "origin", "git@github.com:owner/repo.git")
            standard = self.run_policy(root)
            self.assertEqual(standard.returncode, 0, standard.stdout)

            ssh_config = base / "ssh_config"
            ssh_config.write_text("Host github-ai\n  HostName github.com\n", encoding="utf-8")
            self.git(root, "remote", "set-url", "origin", "git@github-ai:owner/repo.git")
            aliased = self.run_policy(root, "--ssh-config", str(ssh_config))
            self.assertEqual(aliased.returncode, 0, aliased.stdout)

            empty_config = base / "empty_config"
            empty_config.write_text("", encoding="utf-8")
            missing = self.run_policy(root, "--ssh-config", str(empty_config))
            self.assertEqual(missing.returncode, 1)
            self.assertIn("github-ai", missing.stdout)

    def test_ssh_config_include_and_alias_listing(self) -> None:
        module = load_module("check_git_policy")
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "included_config").write_text("Host github-inc\n  HostName github.com\n", encoding="utf-8")
            main_config = base / "ssh_config"
            main_config.write_text("Include included_config\nHost github-ai # comment\n  HostName github.com\n", encoding="utf-8")
            blocks = module.parse_ssh_config_file(main_config)
            self.assertEqual(module.hostname_for_alias(blocks, "github-inc"), "github.com")
            self.assertEqual(module.hostname_for_alias(blocks, "github-ai"), "github.com")
            self.assertIn("github-ai", module.exact_aliases(blocks))
            listed = run_script("check_git_policy.py", "--list-ssh-aliases", "--ssh-config", str(main_config))
            self.assertEqual(listed.returncode, 0, listed.stdout)
            self.assertIn("github-inc -> github.com", listed.stdout)

    def test_https_exception_and_token_in_url(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            self.make_repo(root)
            self.git(root, "remote", "add", "origin", "https://github.com/owner/repo.git")

            denied = self.run_policy(root)
            self.assertEqual(denied.returncode, 1)

            allowed = self.run_policy(root, "--allow-https-remote", "origin")
            self.assertEqual(allowed.returncode, 0, allowed.stdout)

            allowed_url = self.run_policy(root, "--allow-https-url", "https://github.com/owner/repo.git")
            self.assertEqual(allowed_url.returncode, 0, allowed_url.stdout)

            self.git(root, "remote", "set-url", "origin", "git@github.com:owner/repo.git")
            self.git(root, "remote", "set-url", "--push", "origin", "https://github.com/owner/repo.git")
            push_denied = self.run_policy(root)
            self.assertEqual(push_denied.returncode, 1)

            self.git(root, "remote", "set-url", "--push", "origin", "git@github.com:owner/repo.git")
            self.git(root, "remote", "set-url", "origin", "https://token@github.com/owner/repo.git")
            token = self.run_policy(root, "--allow-https-remote", "origin")
            self.assertEqual(token.returncode, 1)
            self.assertIn("userinfo", token.stdout)
            self.assertNotIn("token@github.com", token.stdout)

    def test_url_rewrite_and_required_local_identity(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            self.make_repo(root)
            self.git(root, "config", "url.https://github.com/.insteadOf", "git@github.com:")
            rewritten = self.run_policy(root)
            self.assertEqual(rewritten.returncode, 1)
            self.assertIn("insteadOf", rewritten.stdout)

            self.git(root, "config", "--unset-all", "url.https://github.com/.insteadof")
            self.git(root, "config", "url.https://github.com/.pushInsteadOf", "git@github.com:")
            push_rewritten = self.run_policy(root)
            self.assertEqual(push_rewritten.returncode, 1)
            self.assertIn("pushInsteadOf", push_rewritten.stdout)
            self.git(root, "config", "--unset-all", "url.https://github.com/.pushinsteadof")

            missing_identity = self.run_policy(root, "--require-local-identity")
            self.assertEqual(missing_identity.returncode, 1)
            self.assertIn("user.name", missing_identity.stdout)

            self.git(root, "config", "user.name", "test")
            self.git(root, "config", "user.email", "test@example.com")
            identified = self.run_policy(root, "--require-local-identity")
            self.assertEqual(identified.returncode, 0, identified.stdout)


ZONED_AGENTS = """# 项目操作规则

<!-- CONSTRAINTS:BEGIN -->
> 约定：AI 署名每次单独询问。
<!-- CONSTRAINTS:END -->

## 文档地图

| 目的 | 先读 |
|---|---|
| 状态 | PROJECT_STATUS |
"""


class AgentsMutationGuardTests(unittest.TestCase):
    def git(self, root: Path, *args: str) -> None:
        subprocess.run(["git", *args], cwd=root, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def commit_all(self, root: Path, message: str) -> None:
        self.git(root, "add", ".")
        subprocess.run(
            ["git", "-c", "user.name=test", "-c", "user.email=test@example.com", "commit", "-m", message],
            cwd=root, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )

    def make_repo(self, root: Path, agents: str) -> None:
        self.git(root, "init", "-b", "main")
        (root / "docs").mkdir(parents=True)
        (root / "scripts").mkdir(parents=True)
        (root / "AGENTS.md").write_text(agents, encoding="utf-8")
        (root / "docs" / "DECISIONS.md").write_text("# 决策\n\n", encoding="utf-8")
        guard_src = SCRIPTS / "check_agents_mutation.py"
        (root / "scripts" / "check_agents_mutation.py").write_bytes(guard_src.read_bytes())
        self.commit_all(root, "init")
        self.git(root, "checkout", "-b", "feat/x")

    def run_guard(self, root: Path):
        return run_script("check_agents_mutation.py", "--repo-root", str(root))

    def test_info_zone_addition_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_repo(root, ZONED_AGENTS)
            with open(root / "AGENTS.md", "a", encoding="utf-8") as f:
                f.write("\n新增一行信息区说明。\n")
            self.commit_all(root, "docs: 补充文档地图说明")
            result = self.run_guard(root)
            self.assertEqual(result.returncode, 0, result.stdout)

    def test_constraint_mutation_requires_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_repo(root, ZONED_AGENTS)
            (root / "AGENTS.md").write_text(
                ZONED_AGENTS.replace("每次单独询问", "按当前任务授权执行"),
                encoding="utf-8",
            )
            self.commit_all(root, "chore: 修正策略")
            result = self.run_guard(root)
            self.assertEqual(result.returncode, 1, result.stdout)

            with open(root / "docs" / "DECISIONS.md", "a", encoding="utf-8") as f:
                f.write("\n### D-0099：调整 AGENTS.md 约束区署名约定\n\n- 批准证据：用户说修正\n")
            self.commit_all(root, "docs: 记录 AGENTS 约束区变更决策 D-0099")
            result = self.run_guard(root)
            self.assertEqual(result.returncode, 0, result.stdout)

    def test_unmarked_file_and_guard_self_change_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_repo(root, "# 项目操作规则\n\n普通说明。\n")
            with open(root / "AGENTS.md", "a", encoding="utf-8") as f:
                f.write("\n新增一行。\n")
            self.commit_all(root, "docs: 更新")
            result = self.run_guard(root)
            self.assertEqual(result.returncode, 1, result.stdout)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_repo(root, ZONED_AGENTS)
            with open(root / "scripts" / "check_agents_mutation.py", "a", encoding="utf-8") as f:
                f.write("\n# comment\n")
            self.commit_all(root, "chore: tweak guard")
            result = self.run_guard(root)
            self.assertEqual(result.returncode, 1, result.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
