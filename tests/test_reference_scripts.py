#!/usr/bin/env python3
"""本仓库 reference scripts 的轻量行为测试；仅使用临时目录，不影响真实仓库。"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "agents-md-authoring" / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))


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
        self.assertIn("缺少必填的 `验证：` section", invalid.stdout)


class ConsoleOutputEncodingTests(unittest.TestCase):
    """CR-0034：CLI 自身 stdout/stderr 的 UTF-8 bytes 契约。"""

    def run_raw(self, name: str, *args: str) -> subprocess.CompletedProcess[bytes]:
        env = script_env()
        env["PYTHONIOENCODING"] = "cp936"
        return subprocess.run(
            [sys.executable, str(SCRIPTS / name), *args],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )

    def test_all_entry_scripts_use_shared_console_helper(self) -> None:
        for path in sorted(SCRIPTS.glob("*.py")):
            if path.name == "_console_output.py":
                continue
            text = path.read_text(encoding="utf-8")
            self.assertIn("from _console_output import configure_stdio_utf8", text, path.name)
            lines = text.splitlines()
            main_index = next((i for i, line in enumerate(lines) if line.startswith("def main(")), None)
            self.assertIsNotNone(main_index, path.name)
            self.assertEqual(lines[main_index + 1], "    configure_stdio_utf8()", path.name)

    def test_helper_degrades_without_reconfigure_or_on_host_errors(self) -> None:
        module = load_module("_console_output")

        class NoReconfigure:
            pass

        class FailingReconfigure:
            def reconfigure(self, **_kwargs):
                raise ValueError("host rejects reconfigure")

        for stream in (NoReconfigure(), FailingReconfigure()):
            with mock.patch.object(sys, "stdout", stream), mock.patch.object(sys, "stderr", stream):
                module.configure_stdio_utf8()

    def test_cp936_lifecycle_output_is_strict_utf8_bytes(self) -> None:
        proc = self.run_raw("check_doc_lifecycle.py", "--root", str(ROOT), "--cr-format-start", "0031")
        self.assertEqual(proc.returncode, 0, proc.stdout.decode("utf-8", errors="replace"))
        text = proc.stdout.decode("utf-8", errors="strict")
        self.assertIn("[OK] 文档生命周期一致性检查通过", text)

    def test_cp936_markdown_links_output_is_strict_utf8_bytes(self) -> None:
        proc = self.run_raw("check_markdown_links.py", str(ROOT), "--exclude", "skills/agents-md-authoring/assets/**")
        self.assertEqual(proc.returncode, 0, proc.stdout.decode("utf-8", errors="replace"))
        text = proc.stdout.decode("utf-8", errors="strict")
        self.assertIn("Markdown 本地链接检查通过", text)


class TemplateIdentityPolicyTests(unittest.TestCase):
    def test_identity_templates_require_explicit_policy_choice(self) -> None:
        agents_text = (ROOT / "skills" / "agents-md-authoring" / "assets" / "AGENTS.template.md").read_text(encoding="utf-8")
        agents_lines = agents_text.splitlines()
        self.assertIn("> 约定：<允许任意贡献者推送 | push 前必须统一作者 | 每次单独询问>", agents_lines)
        self.assertNotIn("> 约定：每次单独询问", agents_lines)
        self.assertNotIn("<name> <<email>>", agents_text)

        governance_text = (ROOT / "skills" / "agents-md-authoring" / "assets" / "GIT_GOVERNANCE.template.md").read_text(encoding="utf-8")
        for enum in ("允许任意贡献者推送", "push 前必须统一作者", "每次单独询问"):
            self.assertIn(f"`{enum}`", governance_text)
        self.assertIn("不得把任一枚举作为模板默认值", governance_text)
        self.assertIn("实例化时至少显式确认", governance_text)


class CommitMessageDisplayWidthTests(unittest.TestCase):
    def message_with_subject(self, subject: str) -> str:
        return (
            subject + "\n\n"
            "正文说明为什么修改、修改了什么以及边界影响，长度足够覆盖正文信息密度下限。\n\n"
            "验证：python tests/test_reference_scripts.py 通过。\n"
        )

    def test_display_width_counts_wide_and_zero_width_chars(self) -> None:
        module = load_module("check_commit_messages")
        self.assertEqual(module.display_width("abc"), 3)
        self.assertEqual(module.display_width("中文"), 4)
        self.assertEqual(module.display_width("——"), 4)
        self.assertEqual(module.display_width("e\u0301"), 1)
        self.assertEqual(module.display_width("a\u200db"), 2)

    def test_subject_width_limit_uses_display_columns(self) -> None:
        passing_subject = "fix: " + ("中" * 33) + "x"  # 5 + 66 + 1 = 72 显示列
        failing_subject = "fix: " + ("中" * 33) + "xy"  # 5 + 66 + 2 = 73 显示列
        ok = run_script_bytes("check_commit_messages.py", self.message_with_subject(passing_subject).encode("utf-8"), "--stdin")
        self.assertEqual(ok.returncode, 0, ok.stdout)
        bad = run_script_bytes("check_commit_messages.py", self.message_with_subject(failing_subject).encode("utf-8"), "--stdin")
        self.assertEqual(bad.returncode, 1)
        self.assertIn("完整首行超过 72 显示列", bad.stdout)


class CommitMessageValidationSectionTests(unittest.TestCase):
    def make_message(self, validation: str, body: str | None = None) -> str:
        if body is None:
            body = "正文说明为什么修改、修改了什么以及边界影响，长度足够覆盖正文信息密度下限。"
        return (
            "fix(commit): 调整验证 section 解析\n"
            "\n"
            f"{body}\n"
            "\n"
            f"{validation}\n"
        )

    def run_stdin(self, message: str) -> subprocess.CompletedProcess[str]:
        return run_script_bytes("check_commit_messages.py", message.encode("utf-8"), "--stdin")

    def test_split_validation_section_ends_at_refs(self) -> None:
        module = load_module("check_commit_messages")
        body = "正文。\n\n验证：\npython a 通过\npython b 通过\nRefs: CR-0018\n"
        without, section = module.split_validation_section(body)
        self.assertEqual(without, "正文。\n\nRefs: CR-0018")
        self.assertEqual(section, "验证：\npython a 通过\npython b 通过")
        self.assertEqual(module.validation_section_text(section), "python a 通过\npython b 通过")

    def test_inline_space_and_freeform_multiline_pass(self) -> None:
        inline = self.run_stdin(self.make_message("验证： python tests/test_reference_scripts.py 通过。"))
        self.assertEqual(inline.returncode, 0, inline.stdout)

        multiline = self.run_stdin(self.make_message(
            "验证：\n"
            "python tests/test_reference_scripts.py 通过\n"
            "未运行 shell 测试（本机无 bash 环境）"
        ))
        self.assertEqual(multiline.returncode, 0, multiline.stdout)

    def test_bullet_multiline_with_refs_passes(self) -> None:
        result = self.run_stdin(self.make_message(
            "验证：\n"
            "- python tests/test_reference_scripts.py — 通过\n"
            "- python skills/agents-md-authoring/scripts/check_prepush.py --repo . — 通过\n"
            "Refs: CR-0018"
        ))
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_empty_or_refs_only_validation_fails_with_examples(self) -> None:
        cases = [
            "验证：",
            "验证：   \nRefs: CR-0018",
            "验证：\nRefs: CR-0018",
        ]
        for validation in cases:
            with self.subTest(validation=validation):
                result = self.run_stdin(self.make_message(validation))
                self.assertEqual(result.returncode, 1)
                self.assertIn("缺少必填的 `验证：` section", result.stdout)
                self.assertIn("合法示例", result.stdout)
                self.assertIn("另起一行或多行", result.stdout)

    def test_validation_section_does_not_count_toward_body_density(self) -> None:
        long_validation = "验证：" + "验证内容很长" * 12 + "。"
        result = self.run_stdin(self.make_message(long_validation, body="正文太短。"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("正文过短", result.stdout)


class CommitMsgHookTests(unittest.TestCase):
    hook = ROOT / "hooks" / "commit-msg"

    def test_hook_wires_commit_msg_file_to_checker(self) -> None:
        self.assertTrue(self.hook.exists())
        text = self.hook.read_text(encoding="utf-8")
        self.assertIn("check_commit_messages.py", text)
        self.assertIn("--file", text)
        self.assertIn("commit 未创建", text)
        self.assertIn("CI 仍是最终权威", text)
        self.assertIn("chmod +x", text)

    def test_hook_shell_syntax(self) -> None:
        sh = shutil.which("sh")
        if sh is None:
            self.skipTest("sh not available on this platform")
        proc = subprocess.run(
            [sh, "-n", str(self.hook)],
            text=True, encoding="utf-8", errors="replace",
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_hook_blocks_bad_commit_and_allows_good_commit(self) -> None:
        if shutil.which("sh") is None:
            self.skipTest("sh not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            env = script_env()
            env["PYTHONIOENCODING"] = "utf-8"

            def git(*args: str) -> subprocess.CompletedProcess[str]:
                return subprocess.run(
                    ["git", *args], cwd=repo, env=env,
                    text=True, encoding="utf-8", errors="replace",
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                )

            self.assertEqual(git("init", "-b", "main").returncode, 0)
            self.assertEqual(git("config", "user.name", "tester").returncode, 0)
            self.assertEqual(git("config", "user.email", "tester@example.com").returncode, 0)
            script_dir = repo / "skills" / "agents-md-authoring" / "scripts"
            script_dir.mkdir(parents=True)
            shutil.copy(SCRIPTS / "check_commit_messages.py", script_dir / "check_commit_messages.py")
            shutil.copy(SCRIPTS / "_console_output.py", script_dir / "_console_output.py")
            hook_target = repo / ".git" / "hooks" / "commit-msg"
            shutil.copy(self.hook, hook_target)
            hook_target.chmod(0o755)

            (repo / "file.txt").write_text("x\n", encoding="utf-8")
            self.assertEqual(git("add", "file.txt").returncode, 0)
            (repo / "bad.msg").write_text(
                "fix(commit): 构造坏提交\n\n正文说明为什么修改、修改了什么以及边界影响，长度足够覆盖正文信息密度下限。\n",
                encoding="utf-8",
            )
            bad = git("commit", "-q", "-F", "bad.msg")
            self.assertNotEqual(bad.returncode, 0, bad.stdout)
            self.assertIn("commit 未创建", bad.stdout)
            self.assertIn("验证：", bad.stdout)
            self.assertNotEqual(git("rev-parse", "--verify", "HEAD").returncode, 0)

            (repo / "good.msg").write_text(
                "fix(commit): 构造好提交\n\n"
                "正文说明为什么修改、修改了什么以及边界影响，长度足够覆盖正文信息密度下限。\n\n"
                "验证：\npython tests/test_reference_scripts.py 通过\n",
                encoding="utf-8",
            )
            good = git("commit", "-q", "-F", "good.msg")
            self.assertEqual(good.returncode, 0, good.stdout)
            self.assertEqual(git("rev-parse", "--verify", "HEAD").returncode, 0)


class DocLifecycleTests(unittest.TestCase):
    def make_repo(self, root: Path, decisions: str, cr_status: str = "approved", extra_docs: dict[str, str] | None = None) -> None:
        (root / "docs" / "changes").mkdir(parents=True)
        (root / "docs" / "DECISIONS.md").write_text(decisions, encoding="utf-8")
        (root / "docs" / "changes" / "CR-0001.md").write_text(
            f"# CR-0001：测试\n\n- 状态：{cr_status}\n- 关联决策：D-0001\n", encoding="utf-8")
        for name, content in (extra_docs or {}).items():
            (root / "docs" / name).write_text(content, encoding="utf-8")

    def run_checker(self, root: Path) -> subprocess.CompletedProcess[str]:
        return run_script("check_doc_lifecycle.py", "--root", str(root))

    def test_valid_repo_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_repo(root, "### D-0001：测试决策\n- 状态：approved\n")
            self.assertEqual(self.run_checker(root).returncode, 0)

    def test_invalid_status_and_stale_pending_decision_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_repo(root, "### D-0001：测试决策\n- 状态：approved\n", cr_status="approved")
            cr = root / "docs" / "changes" / "CR-0001.md"
            cr.write_text("# CR-0001：测试\n\n- 状态：approved\n- 关联决策：待建 D-0001\n", encoding="utf-8")
            result = self.run_checker(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("失步", result.stdout)

            cr.write_text("# CR-0001：测试\n\n- 状态：doing\n- 关联决策：D-0001\n", encoding="utf-8")
            result = self.run_checker(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("枚举", result.stdout)

    def test_dangling_reference_fails_and_cross_project_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_repo(
                root,
                "### D-0001：测试决策\n- 状态：approved\n",
                extra_docs={"NOTE.md": "引用不存在的 D-9999 应失败；跨项目 gh-token-broker:D-0019 不算本仓库引用。\n"},
            )
            result = self.run_checker(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("D-9999", result.stdout)
            self.assertNotIn("D-0019", result.stdout)

            (root / "docs" / "NOTE.md").write_text("跨项目引用 gh-token-broker:D-0019 单独存在时通过。\n", encoding="utf-8")
            self.assertEqual(self.run_checker(root).returncode, 0)

    def test_decision_heading_status_duplicate_and_reference_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bad_decisions = (
                "### D-0001：测试决策\n- 状态：doing\n\n"
                "### D-0001：重复决策\n- 状态：approved\n"
            )
            self.make_repo(root, bad_decisions)
            result = self.run_checker(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("D-0001", result.stdout)
            self.assertIn("重复", result.stdout)
            self.assertIn("不在枚举", result.stdout)

            reference_only = "### D-0001：测试决策\n- 状态：approved\n\n这里引用 D-9999，但它不是决策 heading。\n"
            (root / "docs" / "DECISIONS.md").write_text(reference_only, encoding="utf-8")
            result = self.run_checker(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("D-9999", result.stdout)

            clean = "### D-0001：测试决策\n- 状态：approved\n"
            (root / "docs" / "DECISIONS.md").write_text(clean, encoding="utf-8")
            self.assertEqual(self.run_checker(root).returncode, 0)

    def test_proposed_cr_pending_decision_reference_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_repo(root, "### D-0001：测试决策\n- 状态：approved\n")
            cr = root / "docs" / "changes" / "CR-0001.md"
            cr.write_text("# CR-0001\n\n- 状态：proposed\n- 关联决策：待建 D-0002\n", encoding="utf-8")
            self.assertEqual(self.run_checker(root).returncode, 0, "proposed CR 向后引用待建决策是合法状态")
            cr.write_text("# CR-0001\n\n- 状态：approved\n- 关联决策：待建 D-0002\n", encoding="utf-8")
            self.assertEqual(self.run_checker(root).returncode, 1, "approved CR 引用未建立决策必须失败")

    def test_duplicate_test_plan_ids_fail_and_unique_ids_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            duplicate_plan = (
                "| T-0001 | 场景一 | 方法 | 期望 |\n"
                "| T-0001 | 场景二 | 方法 | 期望 |\n"
            )
            self.make_repo(root, "### D-0001：测试决策\n- 状态：approved\n", extra_docs={"TEST_PLAN.md": duplicate_plan})
            result = self.run_checker(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("T-0001", result.stdout)

            unique_plan = (
                "| T-0001 | 场景一 | 方法 | 期望 |\n"
                "| T-0002 | 场景二 | 方法 | 期望 |\n"
            )
            (root / "docs" / "TEST_PLAN.md").write_text(unique_plan, encoding="utf-8")
            self.assertEqual(self.run_checker(root).returncode, 0)


class CommitMessageGitRangeEncodingTests(unittest.TestCase):
    def git(self, root: Path, *args: str) -> None:
        subprocess.run(["git", *args], cwd=root, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def commit_file(self, root: Path, payload: bytes) -> None:
        (root / "msg.txt").write_bytes(payload)
        self.git(root, "add", ".")
        subprocess.run(
            ["git", "-c", "user.name=test", "-c", "user.email=test@example.com", "commit", "-F", "msg.txt"],
            cwd=root, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )

    good_message = (
        "fix(commit): 修复编码检查测试\n"
        "\n"
        "为了验证 UTF-8 中文提交可以正常通过门禁检查，构造足够长度的正文用于覆盖最小板书要求。\n"
        "\n"
        "验证：python tests/test_reference_scripts.py 通过。\n"
    )

    def test_utf8_commit_passes_and_gbk_bytes_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.git(root, "init", "-b", "main")
            (root / "f.txt").write_text("x\n", encoding="utf-8")
            self.commit_file(root, self.good_message.encode("utf-8"))
            ok = run_script("check_commit_messages.py", "--git-range", "HEAD", "--repo", str(root))
            self.assertEqual(ok.returncode, 0, ok.stdout)

            gbk_payload = self.good_message.encode("gbk")
            (root / "f.txt").write_text("y\n", encoding="utf-8")
            self.commit_file(root, gbk_payload)
            bad = run_script("check_commit_messages.py", "--git-range", "HEAD", "--repo", str(root))
            # 行为不变量：编码损坏的 commit 必须 FAIL。实测 Git for Windows 会把非法字节按
            # Latin-1 转码为合法 UTF-8 mojibake（无 CJK），由中文字符检查捕获；严格 UTF-8
            # 检查作为其他平台/工具链的纵深防御。两种路径都算正确检出。
            self.assertEqual(bad.returncode, 1)
            self.assertIn("[FAIL]", bad.stdout)
            self.assertRegex(bad.stdout, "UTF-8|中文")
            self.assertIn("[OK]", bad.stdout)  # 正常中文 commit 不受影响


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


class GovernanceContractValidatorTests(unittest.TestCase):
    """validate_governance_contract.py 合成测试：合法契约、重复 id、未知谓词、缺失资产、版本非法、双向漂移。"""

    def make_skill_root(self, root: Path, contract: dict, required_files: str) -> None:
        import json

        (root / "references").mkdir(parents=True)
        (root / "scripts").mkdir(parents=True)
        (root / "references" / "required-files.md").write_text(required_files, encoding="utf-8")
        (root / "governance-contract.json").write_text(json.dumps(contract, ensure_ascii=False, indent=2), encoding="utf-8")

    def base_contract(self) -> dict:
        return {
            "contract_version": "1.0.0",
            "skill": "test-skill",
            "predicates": {
                "uses_git": {"type": "boolean", "unknown": "blocks_completion", "question": "项目是否使用 git？"},
            },
            "items": [
                {
                    "id": "git.commit-governance",
                    "title": "Git 治理",
                    "requirement": "conditional",
                    "applies_when": {"all": ["uses_git"]},
                    "docs_section": "B. Git 协作必备",
                    "required_evidence": [{"type": "target_path", "value": "docs/GIT_GOVERNANCE.md"}],
                    "provided_assets": {"references": [], "templates": [], "scripts": ["scripts/check_git_policy.py"]},
                }
            ],
        }

    def base_required_files(self) -> str:
        return (
            "# 必备文件\n\n"
            "## B. Git 协作必备\n\n"
            "| 文件 | 作用 |\n"
            "|---|---|\n"
            "| `docs/GIT_GOVERNANCE.md` | git 治理 |\n"
        )

    def run_validator(self, root: Path) -> subprocess.CompletedProcess[str]:
        return run_script("validate_governance_contract.py", "--skill-root", str(root))

    def test_valid_contract_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_skill_root(root, self.base_contract(), self.base_required_files())
            (root / "scripts" / "check_git_policy.py").write_text("# stub\n", encoding="utf-8")
            result = self.run_validator(root)
            self.assertEqual(result.returncode, 0, result.stdout)

    def test_duplicate_item_id_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            contract = self.base_contract()
            contract["items"].append(dict(contract["items"][0]))
            self.make_skill_root(root, contract, self.base_required_files())
            (root / "scripts" / "check_git_policy.py").write_text("# stub\n", encoding="utf-8")
            result = self.run_validator(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("重复", result.stdout)

    def test_unknown_predicate_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            contract = self.base_contract()
            contract["items"][0]["applies_when"] = {"any": ["uses_git", "nonexistent_predicate"]}
            self.make_skill_root(root, contract, self.base_required_files())
            (root / "scripts" / "check_git_policy.py").write_text("# stub\n", encoding="utf-8")
            result = self.run_validator(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("nonexistent_predicate", result.stdout)

    def test_missing_asset_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_skill_root(root, self.base_contract(), self.base_required_files())
            # 故意不创建 scripts/check_git_policy.py
            result = self.run_validator(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("check_git_policy.py", result.stdout)

    def test_invalid_contract_version_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            contract = self.base_contract()
            contract["contract_version"] = "1.0"
            self.make_skill_root(root, contract, self.base_required_files())
            (root / "scripts" / "check_git_policy.py").write_text("# stub\n", encoding="utf-8")
            result = self.run_validator(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("SemVer", result.stdout)

    def test_forward_and_reverse_drift(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # 正向：contract target_path 未出现在 required-files.md
            contract = self.base_contract()
            contract["items"][0]["required_evidence"].append({"type": "target_path", "value": "docs/COMMIT_MESSAGES.md"})
            self.make_skill_root(root, contract, self.base_required_files())
            (root / "scripts" / "check_git_policy.py").write_text("# stub\n", encoding="utf-8")
            forward = self.run_validator(root)
            self.assertEqual(forward.returncode, 1)
            self.assertIn("正向漂移", forward.stdout)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # 反向：required-files.md 中的路径未被 contract 覆盖
            required = self.base_required_files() + "| `docs/BRANCHING.md` | 分支治理 |\n"
            self.make_skill_root(root, self.base_contract(), required)
            (root / "scripts" / "check_git_policy.py").write_text("# stub\n", encoding="utf-8")
            reverse = self.run_validator(root)
            self.assertEqual(reverse.returncode, 1)
            self.assertIn("反向漂移", reverse.stdout)
            self.assertIn("docs/BRANCHING.md", reverse.stdout)

    def test_real_contract_is_valid(self) -> None:
        skill_root = SCRIPTS.parent
        result = run_script("validate_governance_contract.py", "--skill-root", str(skill_root))
        self.assertEqual(result.returncode, 0, result.stdout)


class GovernanceContractEvaluatorTests(unittest.TestCase):
    """evaluate_governance_contract.py 与语言无关 test vectors 的行为测试。"""

    def vectors(self) -> dict:
        path = ROOT / "skills" / "agents-md-authoring" / "references" / "governance-contract-test-vectors.json"
        return json.loads(path.read_text(encoding="utf-8"))

    def test_hash_vectors_use_raw_bytes(self) -> None:
        module = load_module("evaluate_governance_contract")
        vectors = self.vectors()["hash_vectors"]
        by_id = {vector["id"]: vector for vector in vectors}
        for vector in vectors:
            digest = module.canonical_sha256_bytes(vector["input_utf8"].encode("utf-8"))
            self.assertEqual(digest, vector["expected_sha256"], vector["id"])
            if "must_differ_from" in vector:
                other = by_id[vector["must_differ_from"]]
                self.assertNotEqual(digest, other["expected_sha256"], vector["id"])

    def test_tri_state_vectors(self) -> None:
        module = load_module("evaluate_governance_contract")
        predicates = {
            "uses_git": {"type": "boolean", "unknown": "blocks_completion"},
            "long_lived_project": {"type": "boolean", "unknown": "blocks_completion"},
        }
        for vector in self.vectors()["tri_state_vectors"]:
            with self.subTest(vector=vector["id"]):
                facts = {
                    name: module.normalize_fact_value(name, value)
                    for name, value in vector["facts"].items()
                }
                result = module.eval_applies_when(vector["expression"], predicates, facts)
                self.assertEqual(result, vector["expected"])

    def test_contract_vectors(self) -> None:
        module = load_module("evaluate_governance_contract")
        for vector in self.vectors()["contract_vectors"]:
            with self.subTest(vector=vector["id"]):
                raw = json.dumps(vector["contract"], ensure_ascii=False).encode("utf-8")
                if "expected_error_contains" in vector:
                    with self.assertRaises(module.EvaluationError) as ctx:
                        module.evaluate_contract(vector["contract"], raw, vector["facts"], vector["supported_major"])
                    self.assertIn(vector["expected_error_contains"], str(ctx.exception))
                    continue
                result = module.evaluate_contract(vector["contract"], raw, vector["facts"], vector["supported_major"])
                expected = vector["expected"]
                self.assertEqual(result["evaluation"]["status"], expected["evaluation_status"])
                if "item_ids" in expected:
                    self.assertEqual([item["id"] for item in result["items"]], expected["item_ids"])
                if "applicability" in expected:
                    actual = {item["id"]: item["applicability"] for item in result["items"]}
                    for item_id, applicability in expected["applicability"].items():
                        self.assertEqual(actual[item_id], applicability)
                if "unknown_item_ids" in expected:
                    self.assertEqual(result["evaluation"]["unknown_item_ids"], expected["unknown_item_ids"])

    def test_cli_outputs_json_and_strict_blocks_unknown(self) -> None:
        plain = run_script("evaluate_governance_contract.py", "--supported-major", "1")
        self.assertEqual(plain.returncode, 0, plain.stdout)
        data = json.loads(plain.stdout)
        contract = json.loads((ROOT / "skills" / "agents-md-authoring" / "governance-contract.json").read_text(encoding="utf-8"))
        self.assertEqual(data["contract"]["contract_version"], contract["contract_version"])
        self.assertRegex(data["contract"]["sha256"], r"^[0-9a-f]{64}$")
        self.assertEqual(len(data["items"]), len(contract["items"]))
        self.assertEqual(data["evaluation"]["status"], "blocked")

        strict = run_script("evaluate_governance_contract.py", "--supported-major", "1", "--strict")
        self.assertEqual(strict.returncode, 1, strict.stdout)


class GovernanceCoverageValidatorTests(unittest.TestCase):
    """validate_governance_coverage.py：example 正例与逐项覆盖/豁免/unknown 负例。"""

    def load_example(self) -> dict:
        path = ROOT / "skills" / "agents-md-authoring" / "references" / "governance-coverage.example.json"
        return json.loads(path.read_text(encoding="utf-8"))

    def write_and_run(self, root: Path, coverage: dict) -> subprocess.CompletedProcess[str]:
        path = root / "coverage.json"
        path.write_text(json.dumps(coverage, ensure_ascii=False, indent=2), encoding="utf-8")
        return run_script("validate_governance_coverage.py", str(path))

    def test_example_passes(self) -> None:
        result = run_script(
            "validate_governance_coverage.py",
            str(ROOT / "skills" / "agents-md-authoring" / "references" / "governance-coverage.example.json"),
        )
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_missing_extra_and_duplicate_items_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            missing = self.load_example()
            removed = missing["items"].pop(0)
            result = self.write_and_run(root, missing)
            self.assertEqual(result.returncode, 1)
            self.assertIn("缺少 contract 治理项", result.stdout)
            self.assertIn(removed["id"], result.stdout)

            extra = self.load_example()
            extra["items"].append({"id": "project.fake-item", "applicability": "applicable", "status": "missing"})
            result = self.write_and_run(root, extra)
            self.assertEqual(result.returncode, 1)
            self.assertIn("project_specific_extensions", result.stdout)

            duplicate = self.load_example()
            duplicate["items"].append(dict(duplicate["items"][0]))
            result = self.write_and_run(root, duplicate)
            self.assertEqual(result.returncode, 1)
            self.assertIn("重复 contract item id", result.stdout)

    def test_waived_requires_approval_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            coverage = self.load_example()
            waived = next(item for item in coverage["items"] if item["status"] == "waived")
            waived["waiver"]["evidence"] = ""
            result = self.write_and_run(Path(tmp), coverage)
            self.assertEqual(result.returncode, 1)
            self.assertIn("waiver.evidence", result.stdout)

    def test_unknown_cannot_claim_complete(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            coverage = self.load_example()
            coverage["predicates"]["uses_agents_constraints"] = {
                "value": "unknown",
                "source": "not_determined",
                "reason": "示例：未检查 AGENTS 约束区",
            }
            row = next(item for item in coverage["items"] if item["id"] == "agents.constraint-mutation-guard")
            row.pop("waiver", None)
            row["applicability"] = "unknown"
            row["status"] = "unknown"
            row["unknown_reason"] = "uses_agents_constraints 未知"
            result = self.write_and_run(Path(tmp), coverage)
            self.assertEqual(result.returncode, 1)
            self.assertIn("存在 unknown 时不得声称 complete", result.stdout)

            coverage["completion"]["status"] = "incomplete"
            result = self.write_and_run(Path(tmp), coverage)
            self.assertEqual(result.returncode, 1)
            self.assertIn("存在 unknown 时 completion.status 必须是 blocked", result.stdout)

    def test_contract_hash_mismatch_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            coverage = self.load_example()
            coverage["companion"]["contract_sha256"] = "0" * 64
            result = self.write_and_run(Path(tmp), coverage)
            self.assertEqual(result.returncode, 1)
            self.assertIn("原始字节 hash 不一致", result.stdout)

    def test_not_applicable_requires_objective_reason_and_consistency(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            coverage = self.load_example()
            row = next(item for item in coverage["items"] if item["id"] == "agents.domain-rules")
            row["not_applicable_reason"] = ""
            result = self.write_and_run(Path(tmp), coverage)
            self.assertEqual(result.returncode, 1)
            self.assertIn("not_applicable_reason", result.stdout)

            coverage = self.load_example()
            row = next(item for item in coverage["items"] if item["id"] == "agents.domain-rules")
            row["status"] = "waived"
            row["waiver"] = {"approved_by": "示例用户", "evidence": "示例批准"}
            result = self.write_and_run(Path(tmp), coverage)
            self.assertEqual(result.returncode, 1)
            self.assertIn("只有 applicable 的治理项才能标记 waived", result.stdout)


class ProjectStatusCheckTests(unittest.TestCase):
    """check_project_status.py 合成测试：新活状态模型正负例。"""

    CLEAN = chr(10).join([
        "# 状态", "",
        "## 状态使用规则", "",
        "执行状态现场查询 git/GitHub/tracking issue。", "",
        "## 人工控制基线", "",
        "| 字段 | 当前值 | 证据 | 更新时间 |",
        "|---|---|---|---|",
        "| 项目生命周期 | 维护中 | PRD | 2026-12-07 |",
        "| 常规授权边界 | push/PR/merge 需当次明确授权 | GIT_GOVERNANCE | 2026-12-07 |", "",
        "## 外部可变事实索引", "",
        "| 外部事实 | 权威来源 | 何时必须核对 | 仓库内允许记录 |",
        "|---|---|---|---|",
        "| CI 运行结果 | GitHub Actions | push 后 | 查询入口 |", "",
        "## 验证证据入口", "",
        "| 对象 | 权威载体 |",
        "|---|---|",
        "| commit 前验证 | commit message |", "",
        "## 未决问题", "",
        "| ID | 问题 | 阻塞什么 | 提议处理 | 状态 |",
        "|---|---|---|---|---|",
        "| Q-0001 | x | x | x | open |", "",
        "## 事故记录（incidents）", "",
        "| 时间 | 事故 | 处置 | 状态 |",
        "|---|---|---|---|",
    ])

    def write_and_run(self, root: Path, text: str, *extra: str) -> subprocess.CompletedProcess[str]:
        target = root / "PROJECT_STATUS.md"
        target.write_text(text, encoding="utf-8")
        return run_script("check_project_status.py", "--file", str(target), *extra)

    def test_clean_status_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = self.write_and_run(Path(tmp), self.CLEAN, "--require-sections")
            self.assertEqual(result.returncode, 0, result.stdout)

    def test_sha_in_snapshot_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad = self.CLEAN.replace(
                "| 项目生命周期 | 维护中 | PRD | 2026-12-07 |",
                "| 远端状态 | 远端为 2f09deecc7eac9fdbb86f18612a4bfc0e0691936 | 观察 | 2026-12-07 |",
            )
            result = self.write_and_run(Path(tmp), bad)
            self.assertEqual(result.returncode, 1)
            self.assertIn("SHA", result.stdout)

    def test_ci_claim_in_snapshot_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad = self.CLEAN.replace(
                "| 项目生命周期 | 维护中 | PRD | 2026-12-07 |",
                "| CI 状态 | CI 已通过 | 观察 | 2026-12-07 |",
            )
            result = self.write_and_run(Path(tmp), bad)
            self.assertEqual(result.returncode, 1)
            self.assertIn("CI", result.stdout)

    def test_transitional_execution_state_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad = self.CLEAN.replace(
                "| 项目生命周期 | 维护中 | PRD | 2026-12-07 |",
                "| CR 状态 | CR-0020 待 push | 观察 | 2026-12-07 |",
            )
            result = self.write_and_run(Path(tmp), bad)
            self.assertEqual(result.returncode, 1)
            self.assertIn("过渡执行状态", result.stdout)

    def test_legacy_validation_snapshot_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            legacy = self.CLEAN + chr(10).join([
                "", "## 验证快照（历史观察）", "",
                "| 时间 | 命令 | 结果 | 限制 |",
                "|---|---|---|---|",
                "| 2026-12-03 | `python x.py` | pass | 提交前工作树 |",
            ])
            result = self.write_and_run(Path(tmp), legacy, "--require-sections")
            self.assertEqual(result.returncode, 1)
            self.assertIn("验证快照", result.stdout)
            self.assertIn("例行验证流水", result.stdout)

    def test_incident_record_with_external_failure_facts_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            incident = self.CLEAN.replace(
                "| 时间 | 事故 | 处置 | 状态 |",
                "| 时间 | 事故 | 处置 | 状态 |" + chr(10) + "| 2026-12-03 | main CI 失败且需后续处置 | 已修复根因 | resolved |",
            )
            result = self.write_and_run(Path(tmp), incident, "--require-sections")
            self.assertEqual(result.returncode, 0, result.stdout)

    def test_resolved_open_question_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad = self.CLEAN.replace("| Q-0001 | x | x | x | open |", "| Q-0001 | x | x | x | resolved |")
            result = self.write_and_run(Path(tmp), bad, "--require-sections")
            self.assertEqual(result.returncode, 1)
            self.assertIn("RESOLVED_QUESTIONS", result.stdout)

    def test_incident_order_and_status_are_checked(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            rows = chr(10).join([
                "| 2026-12-03 | old | x | resolved |",
                "| 2026-12-07 | new | x | 已修复 |",
            ])
            bad = self.CLEAN.replace("| 时间 | 事故 | 处置 | 状态 |", "| 时间 | 事故 | 处置 | 状态 |" + chr(10) + rows)
            result = self.write_and_run(Path(tmp), bad, "--require-sections")
            self.assertEqual(result.returncode, 1)
            self.assertIn("倒序", result.stdout)
            self.assertIn("open/mitigated/resolved", result.stdout)

    def test_missing_sections_fail_with_require_sections(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            minimal = chr(10).join(["# 状态", "", "## 人工控制基线", "", "| 字段 | 当前值 |", "|---|---|", "| 阶段 | x |"])
            result = self.write_and_run(Path(tmp), minimal, "--require-sections")
            self.assertEqual(result.returncode, 1)
            self.assertIn("外部可变事实索引", result.stdout)


class ExternalStatusTests(unittest.TestCase):
    """check_external_status.py 合成测试：slug 解析、离线模式、本地路径 remote、mock API。"""

    def git(self, root: Path, *args: str) -> None:
        subprocess.run(["git", *args], cwd=root, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def commit_all(self, root: Path, message: str) -> None:
        self.git(root, "add", ".")
        subprocess.run(
            ["git", "-c", "user.name=test", "-c", "user.email=test@example.com", "commit", "-m", message],
            cwd=root, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )

    def test_parse_github_slug(self) -> None:
        module = load_module("check_external_status")
        self.assertEqual(module.parse_github_slug("git@github.com:owner/repo.git"), "owner/repo")
        self.assertEqual(module.parse_github_slug("https://github.com/owner/repo.git"), "owner/repo")
        self.assertIsNone(module.parse_github_slug("git@gitlab.com:owner/repo.git"))
        # SSH alias 默认无法证明指向 GitHub；提供 resolver 后可解析
        self.assertIsNone(module.parse_github_slug("git@github-ai:owner/repo.git"))
        resolved = module.parse_github_slug("git@github-ai:owner/repo.git", host_resolver=lambda host: "github.com")
        self.assertEqual(resolved, "owner/repo")

    def test_offline_mode_local_facts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            root.mkdir()
            self.git(root, "init", "-b", "main")
            (root / "a.txt").write_text("x\n", encoding="utf-8")
            self.commit_all(root, "init")
            result = run_script("check_external_status.py", "--repo-root", str(root), "--offline")
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("local HEAD:", result.stdout)
            self.assertIn("--offline", result.stdout)

    def test_local_path_remote_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            remote = base / "remote.git"
            subprocess.run(["git", "init", "--bare", str(remote)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            root = base / "repo"
            root.mkdir()
            self.git(root, "init", "-b", "main")
            (root / "a.txt").write_text("x\n", encoding="utf-8")
            self.commit_all(root, "init")
            self.git(root, "remote", "add", "origin", str(remote))
            self.git(root, "push", "-u", "origin", "main")
            result = run_script("check_external_status.py", "--repo-root", str(root), "--branch", "main")
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("remote origin/main:", result.stdout)
            self.assertIn("一致", result.stdout)

    def test_actions_api_mocked(self) -> None:
        module = load_module("check_external_status")
        payload = json.dumps(
            {"workflow_runs": [{"id": 123, "status": "completed", "conclusion": "success", "event": "push", "created_at": "2026-12-03T00:00:00Z"}]}
        ).encode("utf-8")

        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self):
                return payload

        with mock.patch.object(module.urllib.request, "urlopen", return_value=FakeResponse()):
            status, detail = module.query_latest_actions_run("owner/repo", "main", token=None)
            self.assertEqual(status, "ok")
            self.assertIn("123", detail)

        import urllib.error

        with mock.patch.object(
            module.urllib.request,
            "urlopen",
            side_effect=urllib.error.HTTPError("url", 403, "Forbidden", None, None),
        ):
            status, detail = module.query_latest_actions_run("owner/repo", "main", token=None)
            self.assertEqual(status, "unavailable")
            self.assertIn("403", detail)

    def test_token_never_printed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            root.mkdir()
            self.git(root, "init", "-b", "main")
            (root / "a.txt").write_text("x\n", encoding="utf-8")
            self.commit_all(root, "init")
            env = script_env()
            env["GITHUB_TOKEN"] = "secret-token-for-test"
            env["PYTHONIOENCODING"] = "utf-8"
            proc = subprocess.run(
                [sys.executable, str(SCRIPTS / "check_external_status.py"), "--repo-root", str(root), "--offline", "--check-actions"],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                env=env,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            self.assertNotIn("secret-token-for-test", proc.stdout)


class MergeCommitExemptionTest(unittest.TestCase):
    """merge commit 默认豁免（CR-0010）：GitHub 机器生成的集成点不适用人工创作规范。"""

    def make_repo_with_merge(self) -> Path:
        tmp = Path(tempfile.mkdtemp(prefix="merge-exempt-test-"))
        self.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=tmp, check=True)
        subprocess.run(["git", "config", "user.name", "tester"], cwd=tmp, check=True)
        subprocess.run(["git", "config", "user.email", "tester@example.com"], cwd=tmp, check=True)
        (tmp / "a.txt").write_text("base", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=tmp, check=True)
        msg = "feat(base): 初始提交" + chr(10) + chr(10) + "正文内容，需要足够长度以满足检查器的正文字符数下限要求，故写长一些。" + chr(10) + chr(10) + "验证：合成仓库构造。"
        subprocess.run(["git", "commit", "-q", "-m", msg], cwd=tmp, check=True)
        # 制造分支与英式 merge commit（模拟 GitHub "Merge pull request"）
        subprocess.run(["git", "checkout", "-q", "-b", "feat"], cwd=tmp, check=True)
        (tmp / "b.txt").write_text("feat", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=tmp, check=True)
        subprocess.run(["git", "commit", "-q", "-m", msg.replace("初始提交", "分支提交")], cwd=tmp, check=True)
        subprocess.run(["git", "checkout", "-q", "main"], cwd=tmp, check=True)
        (tmp / "c.txt").write_text("main-diverge", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=tmp, check=True)
        subprocess.run(["git", "commit", "-q", "-m", msg.replace("初始提交", "主线提交")], cwd=tmp, check=True)
        subprocess.run(["git", "merge", "--no-ff", "-m", "Merge pull request #1 from x/feat", "feat"], cwd=tmp, check=True)
        return tmp

    def run_checker(self, repo: Path, *extra: str) -> subprocess.CompletedProcess[str]:
        env = script_env()
        env["PYTHONIOENCODING"] = "utf-8"
        return subprocess.run(
            [sys.executable, str(SCRIPTS / "check_commit_messages.py"),
             "--git-range", "HEAD", "--repo", str(repo), *extra],
            text=True, encoding="utf-8", errors="replace", env=env,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )

    def test_merge_commit_exempted_by_default(self):
        repo = self.make_repo_with_merge()
        proc = self.run_checker(repo)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn("merge commit", proc.stdout, "应透明提示豁免的 merge 数量")

    def test_include_merges_strict_mode_fails_english_merge(self):
        repo = self.make_repo_with_merge()
        proc = self.run_checker(repo, "--include-merges")
        self.assertNotEqual(proc.returncode, 0, "严格模式下英文 merge commit 必须失败")

    def test_only_merges_in_range_passes_vacuously(self):
        repo = self.make_repo_with_merge()
        env = script_env()
        env["PYTHONIOENCODING"] = "utf-8"
        # HEAD~1..HEAD 只含 merge commit 自身（merge 尖）——用 merge commit 的 range 只圈它
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "check_commit_messages.py"),
             "--git-range", "HEAD^1..HEAD", "--repo", str(repo)],
            text=True, encoding="utf-8", errors="replace", env=env,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )
        # HEAD^1..HEAD 含 merge 与分支侧提交；只验证不会因为豁免后为空而 error=2
        self.assertIn(proc.returncode, (0, 1), "不得因豁免后为空报 usage error")


class CheckPrepushTest(unittest.TestCase):
    """check_prepush.py 合成仓库测试：bad commit 触发门禁失败、空范围 vacuously 通过。"""

    def make_repo(self) -> Path:
        tmp = Path(tempfile.mkdtemp(prefix="prepush-test-"))
        self.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=tmp, check=True)
        subprocess.run(["git", "config", "user.name", "tester"], cwd=tmp, check=True)
        subprocess.run(["git", "config", "user.email", "tester@example.com"], cwd=tmp, check=True)
        return tmp

    def run_gate(self, repo: Path) -> subprocess.CompletedProcess[str]:
        env = script_env()
        env["PYTHONIOENCODING"] = "utf-8"
        return subprocess.run(
            [sys.executable, str(SCRIPTS / "check_prepush.py"), "--repo", str(repo),
             "--base", "HEAD", "--skip-tests"],
            text=True, encoding="utf-8", errors="replace", env=env,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )

    def test_bad_commit_message_fails_gate(self):
        repo = self.make_repo()
        (repo / "a.txt").write_text("x", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=repo, check=True)
        subprocess.run(["git", "commit", "-q", "-m", "update stuff"], cwd=repo, check=True)
        proc = self.run_gate(repo)
        self.assertNotEqual(proc.returncode, 0, "无信息量提交必须触发门禁失败")
        self.assertIn("commit messages", proc.stdout)

    def test_empty_outgoing_range_passes_commit_check(self):
        repo = self.make_repo()
        (repo / "a.txt").write_text("x", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=repo, check=True)
        subprocess.run(
            ["git", "commit", "-q", "-m",
             "feat(test): 合成提交" + chr(10) + chr(10) + "正文。" + chr(10) + chr(10) + "验证：合成环境构造。"],
            cwd=repo, check=True)
        # base 传 HEAD 自身 => range 为空，commit 检查应 vacuously 通过（不 FAIL）
        proc = self.run_gate(repo)
        self.assertNotIn("[FAIL] commit messages", proc.stdout)

    def test_unicode_failure_output_does_not_crash_cp936_console(self):
        repo = self.make_repo()
        (repo / "a.txt").write_text("x", encoding="utf-8")
        (repo / "tests").mkdir()
        (repo / "tests" / "test_unicode_failure.py").write_text(
            "import sys\n"
            "sys.stdout.buffer.write('子检查失败 \\u02b1\\n'.encode('utf-8'))\n"
            "sys.stdout.buffer.flush()\n"
            "raise SystemExit(1)\n",
            encoding="utf-8",
        )
        subprocess.run(["git", "add", "."], cwd=repo, check=True)
        subprocess.run(
            ["git", "commit", "-q", "-m",
             "feat(test): 合成提交" + chr(10) + chr(10) + "正文。" + chr(10) + chr(10) + "验证：合成环境构造。"],
            cwd=repo, check=True)

        env = script_env()
        env["PYTHONIOENCODING"] = "cp936"
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "check_prepush.py"), "--repo", str(repo), "--base", "HEAD"],
            env=env,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )
        output = proc.stdout.decode("utf-8", errors="strict")
        self.assertEqual(proc.returncode, 1, output)
        self.assertIn("[FAIL] tests/test_unicode_failure.py", output)
        self.assertIn("门禁失败", output)
        self.assertNotIn("UnicodeEncodeError", output)
        self.assertNotIn("Traceback", output)

    def test_missing_repo_fails_fast(self):
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "check_prepush.py"), "--repo", "/nonexistent-xyz"],
            text=True, encoding="utf-8", errors="replace",
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )
        self.assertNotEqual(proc.returncode, 0)


class ExecutionTrackingTests(unittest.TestCase):
    """CR-0020 execution tracking：标题、CR 字段、组合 Refs 的机器边界。"""

    def base_message(self, refs_line: str | None) -> str:
        refs = "" if refs_line is None else refs_line + chr(10)
        return (
            "docs(tracking): 调整执行追踪引用" + chr(10) + chr(10) +
            "正文说明为什么修改、修改了什么以及边界影响，长度足够覆盖正文信息密度下限。" + chr(10) + chr(10) +
            "验证：python tests/test_reference_scripts.py 通过。" + chr(10) + refs
        )

    def test_refs_combination_passes_and_bad_refs_fail(self) -> None:
        ok = run_script_bytes("check_commit_messages.py", self.base_message("Refs: CR-0020, #22, D-0025").encode("utf-8"), "--stdin")
        self.assertEqual(ok.returncode, 0, ok.stdout)
        for refs in ("Refs:", "Refs: 相关讨论"):
            with self.subTest(refs=refs):
                bad = run_script_bytes("check_commit_messages.py", self.base_message(refs).encode("utf-8"), "--stdin")
                self.assertEqual(bad.returncode, 1)
                self.assertIn("Refs:", bad.stdout)

    def test_issue_only_refs_passes_and_embedded_hash_refs_fail(self) -> None:
        ok = run_script_bytes("check_commit_messages.py", self.base_message("Refs: #74").encode("utf-8"), "--stdin")
        self.assertEqual(ok.returncode, 0, ok.stdout)
        for refs in ("Refs: x#74", "Refs: #74x"):
            with self.subTest(refs=refs):
                bad = run_script_bytes("check_commit_messages.py", self.base_message(refs).encode("utf-8"), "--stdin")
                self.assertEqual(bad.returncode, 1)
                self.assertIn("Refs:", bad.stdout)

    def test_tracking_title_ascii_colon_boundary(self) -> None:
        module = load_module("report_project_status")
        self.assertTrue(module.TRACKING_TITLE_RE.match("[tracking] CR-0020: 项目状态"))
        self.assertTrue(module.TRACKING_TITLE_RE.match("[tracking] installer-refactor: 安装器"))
        self.assertFalse(module.TRACKING_TITLE_RE.match("[tracking] CR-0020：项目状态"), "全角冒号不匹配是已知边界")
        self.assertFalse(module.TRACKING_TITLE_RE.match("CR-0020: 项目状态"))

    def test_cr_tracking_parse_and_missing_reconciliation(self) -> None:
        module = load_module("report_project_status")
        valid = module.parse_cr_tracking("0021", "- 状态：proposed\n- 执行追踪：#42\n")
        self.assertEqual(valid["parse_state"], "issue")
        self.assertEqual(valid["issue"], 42)
        exempt = module.parse_cr_tracking("0021", "- 状态：proposed\n- 执行追踪：用户豁免（小改动，用户批准）\n")
        self.assertEqual(exempt["parse_state"], "exempt")
        missing = module.parse_cr_tracking("0021", "- 状态：proposed\n")
        high, review = module.missing_tracking_findings([missing])
        self.assertEqual(len(high), 1)
        self.assertEqual(review, [])
        invalid_old = module.parse_cr_tracking("0020", "- 状态：approved\n- 执行追踪：待查\n")
        high, review = module.missing_tracking_findings([invalid_old])
        self.assertEqual(high, [])
        self.assertEqual(len(review), 1)

    def test_doc_lifecycle_enforces_tracking_for_new_crs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs" / "changes").mkdir(parents=True)
            (root / "docs" / "DECISIONS.md").write_text("### D-0001：测试决策\n- 状态：approved\n", encoding="utf-8")
            cr = root / "docs" / "changes" / "CR-0021.md"
            cr.write_text("# CR-0021：测试\n\n- 状态：proposed\n- 关联决策：待建 D-0002\n", encoding="utf-8")
            missing = run_script("check_doc_lifecycle.py", "--root", str(root))
            self.assertEqual(missing.returncode, 1)
            self.assertIn("执行追踪", missing.stdout)
            cr.write_text("# CR-0021：测试\n\n- 状态：proposed\n- 关联决策：待建 D-0002\n- 执行追踪：#42\n", encoding="utf-8")
            self.assertEqual(run_script("check_doc_lifecycle.py", "--root", str(root)).returncode, 0)
            cr2 = root / "docs" / "changes" / "CR-0022.md"
            cr2.write_text("# CR-0022：共享 umbrella\n\n- 状态：proposed\n- 关联决策：待建 D-0003\n- 执行追踪：#42\n", encoding="utf-8")
            self.assertEqual(run_script("check_doc_lifecycle.py", "--root", str(root)).returncode, 0, "多个 CR 可共享同一 umbrella issue")
            cr2.unlink()
            cr.write_text("# CR-0021：测试\n\n- 状态：proposed\n- 关联决策：待建 D-0002\n- 执行追踪：用户豁免（示例批准证据）\n", encoding="utf-8")
            self.assertEqual(run_script("check_doc_lifecycle.py", "--root", str(root)).returncode, 0)

    def test_cr_format_start_checks_new_structure_and_checkbox(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs" / "changes").mkdir(parents=True)
            (root / "docs" / "DECISIONS.md").write_text("### D-0001：测试决策\n- 状态：approved\n", encoding="utf-8")
            def body(extra: str = "", metadata: str = "- 状态：proposed\n- 类型：process\n- 关联决策：待建 D-0002\n- 创建日期：2026-12-07\n- 执行追踪：#42\n") -> str:
                sections = "\n\n".join(f"## {name}\n\n内容。" for name in ["摘要","背景与问题","目标","非目标","提案","范围","下游传播","影响、风险与回滚","替代方案","验证"])
                return f"# CR-0031：测试\n\n{metadata}\n\n{extra}{sections}\n"
            cr = root / "docs" / "changes" / "CR-0031.md"
            cr.write_text(body(), encoding="utf-8")
            args = ("--root", str(root), "--cr-format-start", "0031")
            self.assertEqual(run_script("check_doc_lifecycle.py", *args).returncode, 0)
            cr.write_text(body(metadata="- 状态：proposed\n- 类型：unknown\n- 关联决策：待建 D-0002\n- 创建日期：2026-12-07\n- 执行追踪：#42\n"), encoding="utf-8")
            bad_type = run_script("check_doc_lifecycle.py", *args)
            self.assertEqual(bad_type.returncode, 1)
            self.assertIn("类型", bad_type.stdout)
            cr.write_text(body(extra="## 实施计划\n\n- [ ] 第一步\n\n"), encoding="utf-8")
            checkbox = run_script("check_doc_lifecycle.py", *args)
            self.assertEqual(checkbox.returncode, 1)
            self.assertIn("checkbox", checkbox.stdout)
            self.assertEqual(run_script("check_doc_lifecycle.py", "--root", str(root)).returncode, 0, "未配置 start 时不启用新格式硬检查")


class InboxRetainedInputsLifecycleTests(unittest.TestCase):
    def git(self, root: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", *args], cwd=str(root), text=True, encoding="utf-8", errors="replace",
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )

    def init_repo(self, root: Path) -> None:
        self.assertEqual(self.git(root, "init", "-q").returncode, 0)
        self.assertEqual(self.git(root, "config", "user.name", "Test").returncode, 0)
        self.assertEqual(self.git(root, "config", "user.email", "test@example.com").returncode, 0)

    def make_docs(self, root: Path) -> None:
        (root / "docs" / "changes").mkdir(parents=True, exist_ok=True)
        (root / "docs" / "DECISIONS.md").write_text("### D-0001：测试决策\n- 状态：approved\n", encoding="utf-8")

    def valid_inbox(self, status: str = "待吸收", extra: str = "") -> str:
        return (
            "# 临时输入\n\n"
            "- 性质：临时产物（inbox）\n"
            f"- 状态：{status}\n"
            "- 创建时间：2999-01-01T00:00:00+00:00\n"
            "- 最近复核时间：2999-01-01T00:00:00+00:00\n"
            "- 复核截止：2999-01-02T00:00:00+00:00\n"
            "- 来源/委托：测试\n"
            "- 吸收目标：待定\n"
            f"{extra}"
        )

    def args(self, root: Path) -> tuple[str, ...]:
        return ("--root", str(root), "--inbox-dir", "inbox", "--retained-inputs-dir", "retained-inputs")

    def test_valid_inbox_and_retained_inputs_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_docs(root)
            self.init_repo(root)
            (root / ".gitignore").write_text("inbox/\n", encoding="utf-8")
            (root / "inbox").mkdir()
            (root / "inbox" / "2999-01-01-research-note.md").write_text(self.valid_inbox(), encoding="utf-8")
            (root / "retained-inputs").mkdir()
            (root / "retained-inputs" / "2999-01-01-important-input.md").write_text(
                "# 保留输入\n\n"
                "- 性质：保留输入材料（retained-inputs）\n"
                "- 创建时间：2999-01-01T00:00:00+00:00\n"
                "- 归档时间：2999-01-02T00:00:00+00:00\n"
                "- 来源/委托：测试\n"
                "- 归档原因：跨工作区依赖\n"
                "- 归档授权证据：用户测试授权\n",
                encoding="utf-8",
            )
            self.assertEqual(run_script("check_doc_lifecycle.py", *self.args(root)).returncode, 0)

    def test_inbox_status_archive_fields_and_time_errors_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_docs(root)
            self.init_repo(root)
            (root / ".gitignore").write_text("inbox/\n", encoding="utf-8")
            (root / "inbox").mkdir()
            target = root / "inbox" / "2999-01-01-research-note.md"
            target.write_text(self.valid_inbox(status="待归档"), encoding="utf-8")
            missing = run_script("check_doc_lifecycle.py", *self.args(root))
            self.assertEqual(missing.returncode, 1)
            self.assertIn("归档原因", missing.stdout)
            target.write_text(self.valid_inbox(status="不存在"), encoding="utf-8")
            bad_status = run_script("check_doc_lifecycle.py", *self.args(root))
            self.assertEqual(bad_status.returncode, 1)
            self.assertIn("状态", bad_status.stdout)
            expired = self.valid_inbox().replace("2999-01-02T00:00:00+00:00", "2020-01-02T00:00:00+00:00")
            target.write_text(expired, encoding="utf-8")
            expired_result = run_script("check_doc_lifecycle.py", *self.args(root))
            self.assertEqual(expired_result.returncode, 1)
            self.assertIn("超过复核截止", expired_result.stdout)
            too_long = self.valid_inbox().replace("2999-01-02T00:00:00+00:00", "2999-01-04T00:00:00+00:00")
            target.write_text(too_long, encoding="utf-8")
            long_result = run_script("check_doc_lifecycle.py", *self.args(root))
            self.assertEqual(long_result.returncode, 1)
            self.assertIn("48 小时", long_result.stdout)

    def test_inbox_no_track_requires_ignore_and_empty_index(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_docs(root)
            self.init_repo(root)
            (root / "inbox").mkdir()
            target = root / "inbox" / "2999-01-01-research-note.md"
            target.write_text(self.valid_inbox(), encoding="utf-8")
            missing_ignore = run_script("check_doc_lifecycle.py", *self.args(root))
            self.assertEqual(missing_ignore.returncode, 1)
            self.assertIn("git ignore", missing_ignore.stdout)
            (root / ".gitignore").write_text("inbox/\n", encoding="utf-8")
            self.assertEqual(self.git(root, "add", "-f", "inbox/2999-01-01-research-note.md").returncode, 0)
            tracked = run_script("check_doc_lifecycle.py", *self.args(root))
            self.assertEqual(tracked.returncode, 1)
            self.assertIn("被 git 追踪", tracked.stdout)

    def test_inbox_no_track_fails_closed_outside_git(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_docs(root)
            result = run_script("check_doc_lifecycle.py", *self.args(root))
            self.assertEqual(result.returncode, 1)
            self.assertIn("不是 git worktree", result.stdout)

    def test_inbox_history_range_catches_transient_add_delete(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_docs(root)
            self.init_repo(root)
            (root / ".gitignore").write_text("inbox/\n", encoding="utf-8")
            self.assertEqual(self.git(root, "add", ".gitignore", "docs").returncode, 0)
            self.assertEqual(self.git(root, "commit", "-q", "-m", "initial").returncode, 0)
            base = self.git(root, "rev-parse", "HEAD").stdout.strip()
            (root / "inbox").mkdir()
            target = root / "inbox" / "2999-01-01-research-note.md"
            target.write_text(self.valid_inbox(), encoding="utf-8")
            self.assertEqual(self.git(root, "add", "-f", "inbox/2999-01-01-research-note.md").returncode, 0)
            self.assertEqual(self.git(root, "commit", "-q", "-m", "add inbox").returncode, 0)
            self.assertEqual(self.git(root, "rm", "-q", "inbox/2999-01-01-research-note.md").returncode, 0)
            self.assertEqual(self.git(root, "commit", "-q", "-m", "remove inbox").returncode, 0)
            args = self.args(root) + ("--inbox-history-range", f"{base}..HEAD")
            result = run_script("check_doc_lifecycle.py", *args)
            self.assertEqual(result.returncode, 1)
            self.assertIn("transient add/delete", result.stdout)

    def test_retained_inputs_metadata_errors_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_docs(root)
            self.init_repo(root)
            (root / ".gitignore").write_text("inbox/\n", encoding="utf-8")
            (root / "retained-inputs").mkdir()
            target = root / "retained-inputs" / "2999-01-01-important-input.md"
            target.write_text(
                "# 保留输入\n\n"
                "- 性质：保留输入材料（retained-inputs）\n"
                "- 创建时间：2999-01-02T00:00:00+00:00\n"
                "- 归档时间：2999-01-01T00:00:00+00:00\n"
                "- 来源/委托：测试\n"
                "- 归档原因：跨工作区依赖\n",
                encoding="utf-8",
            )
            result = run_script("check_doc_lifecycle.py", *self.args(root))
            self.assertEqual(result.returncode, 1)
            self.assertIn("归档授权证据", result.stdout)
            self.assertIn("归档时间不得早于创建时间", result.stdout)

    def test_inbox_options_disabled_behavior_unchanged_without_git(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_docs(root)
            self.assertEqual(run_script("check_doc_lifecycle.py", "--root", str(root)).returncode, 0)


class SkillMetadataTests(unittest.TestCase):
    def test_skill_frontmatter_metadata_matches_project_version(self) -> None:
        text = (ROOT / "skills" / "agents-md-authoring" / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        frontmatter = text.split("---\n", 2)[1]
        self.assertIn("name: agents-md-authoring\n", frontmatter)
        self.assertIn("description:", frontmatter)
        self.assertIn("license: LGPL-2.1-only\n", frontmatter)
        self.assertIn("compatibility:", frontmatter)
        compatibility = next(line.split(":", 1)[1].strip() for line in frontmatter.splitlines() if line.startswith("compatibility:"))
        self.assertLessEqual(len(compatibility), 500)
        self.assertIn("metadata:\n  version: ", frontmatter)
        version = next(line.split(":", 1)[1].strip() for line in frontmatter.splitlines() if line.startswith("  version: "))
        self.assertEqual(version, (ROOT / "VERSION").read_text(encoding="utf-8").strip())
        contract = (ROOT / "skills" / "agents-md-authoring" / "governance-contract.json").read_text(encoding="utf-8")
        self.assertNotIn('"contract_version": "' + version + '"', contract, "项目版本与 contract version 不得混用")


class ExecutionRecoveryAndInvocationTests(unittest.TestCase):
    def test_recovery_required_semantics_stub(self) -> None:
        module = load_module("report_project_status")
        self.assertEqual(
            module.recovery_required_signal(has_start=True, has_handoff=False, has_linked_pr=False),
            "recovery-required",
        )
        self.assertIsNone(module.recovery_required_signal(has_start=True, has_handoff=True, has_linked_pr=False))
        self.assertIsNone(module.recovery_required_signal(has_start=True, has_handoff=False, has_linked_pr=True))
        self.assertIsNone(module.recovery_required_signal(has_start=False, has_handoff=False, has_linked_pr=False))

    def test_quality_and_prepush_project_status_invocations_aligned(self) -> None:
        quality = (ROOT / ".github" / "workflows" / "quality.yml").read_text(encoding="utf-8")
        prepush = (SCRIPTS / "check_prepush.py").read_text(encoding="utf-8")
        self.assertIn("check_prepush.py", quality)
        self.assertIn("--mode ci", quality)
        self.assertIn("--allow-https-remote origin", quality)
        self.assertNotIn("python tests/test_reference_scripts.py", quality, "CI 不得绕过共享 runner 手工枚举测试")
        self.assertIn('"--require-sections"', prepush)
        self.assertIn('glob("test_*.py")', prepush, "compile/test 枚举必须来自共享 runner")
        self.assertIn("人工控制基线", (SCRIPTS / "check_project_status.py").read_text(encoding="utf-8"))

    def test_issue_replacement_uses_forward_refs(self) -> None:
        old_refs = "Refs: CR-0020, #22, D-0025"
        new_refs = "Refs: CR-0020, #43, D-0025"
        base = ExecutionTrackingTests().base_message
        old_result = run_script_bytes("check_commit_messages.py", base(old_refs).encode("utf-8"), "--stdin")
        new_result = run_script_bytes("check_commit_messages.py", base(new_refs).encode("utf-8"), "--stdin")
        self.assertEqual(old_result.returncode, 0, old_result.stdout)
        self.assertEqual(new_result.returncode, 0, new_result.stdout)


class ReportProjectStatusTests(unittest.TestCase):
    """report_project_status.py v1 合成测试。"""

    def git(self, root: Path, *args: str) -> None:
        subprocess.run(["git", *args], cwd=root, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def make_repo(self, root: Path) -> None:
        self.git(root, "init", "-b", "main")
        (root / "docs" / "changes").mkdir(parents=True)
        (root / "docs" / "DECISIONS.md").write_text("### D-0001：测试\n- 状态：approved\n", encoding="utf-8")
        (root / "docs" / "changes" / "CR-0021.md").write_text(
            "# CR-0021：测试\n\n- 状态：proposed\n- 执行追踪：\n", encoding="utf-8"
        )
        (root / "README.md").write_text("x\n", encoding="utf-8")
        self.git(root, "add", ".")
        subprocess.run(
            ["git", "-c", "user.name=test", "-c", "user.email=test@example.com", "commit", "-m", "test"],
            cwd=root, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )

    def test_synthetic_repo_reports_missing_and_unavailable_without_failure(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_repo(root)
            result = run_script("report_project_status.py", "--repo-root", str(root), "--check-github")
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("missing-tracking-high-confidence", result.stdout)
            self.assertIn("CR-0021", result.stdout)
            self.assertIn("unavailable", result.stdout)
            self.assertIn("不得原样写回 PROJECT_STATUS", result.stdout)

    def test_github_output_includes_optional_facts_and_never_prints_token(self) -> None:
        module = load_module("report_project_status")
        secret = "fake-token-for-output-test"
        rows = [{"issue": 22, "cr": "CR-0020"}]

        def fake_api(slug: str, path: str, token: str):
            self.assertEqual(token, secret)
            if path.startswith("/issues/22"):
                return "ok", {"state": "open", "title": "[tracking] CR-0020: x"}
            if path.startswith("/pulls"):
                return "ok", [{"number": 1}]
            if path.startswith("/actions/runs"):
                return "ok", {"workflow_runs": [{"id": 123, "status": "completed", "conclusion": "success"}]}
            if path.startswith("/issues?"):
                return "ok", [{"number": 22, "title": "[tracking] CR-0020: x"}]
            raise AssertionError(path)

        old_api = module.github_api
        old_token = os.environ.get("GITHUB_TOKEN")
        try:
            module.github_api = fake_api
            os.environ["GITHUB_TOKEN"] = secret
            from io import StringIO
            from contextlib import redirect_stdout
            buf = StringIO()
            with redirect_stdout(buf):
                module.check_github("owner/repo", rows)
            out = buf.getvalue()
        finally:
            module.github_api = old_api
            if old_token is None:
                os.environ.pop("GITHUB_TOKEN", None)
            else:
                os.environ["GITHUB_TOKEN"] = old_token
        self.assertIn("issue #22", out)
        self.assertIn("open PR count: 1", out)
        self.assertIn("latest actions run", out)
        self.assertIn("open tracking issues recognized by title: 1", out)
        self.assertNotIn(secret, out)

    def test_porcelain_first_unstaged_line_not_misclassified(self) -> None:
        module = load_module("report_project_status")
        counts = module.parse_status_porcelain(" M docs/A.md\n?? new.txt\n")
        self.assertEqual(counts, {"staged": 0, "unstaged": 1, "untracked": 1})


class DocAuthorityRegistryTests(unittest.TestCase):
    """check_doc_authority.py：authority registry 最小键集与权威路径校验。"""

    def write_registry_repo(self, root: Path, facts: list[dict]) -> None:
        docs = root / "docs"
        docs.mkdir(parents=True, exist_ok=True)
        (docs / "RESOLVED_QUESTIONS.md").write_text("# resolved\n", encoding="utf-8")
        registry = {
            "version": 1,
            "facts": facts,
            "scan": {"include": ["docs/**/*.md"], "exclude": []},
        }
        (docs / "authority-registry.json").write_text(json.dumps(registry, ensure_ascii=False), encoding="utf-8")

    def valid_fact(self) -> dict:
        return {
            "id": "resolved-questions-archive",
            "description": "已解决问题归档",
            "authority": "docs/RESOLVED_QUESTIONS.md",
            "forbiddenElsewhere": [],
            "allowedIn": ["docs/RESOLVED_QUESTIONS.md"],
        }

    def run_authority(self, root: Path) -> subprocess.CompletedProcess[str]:
        return run_script("check_doc_authority.py", "--root", str(root), "--registry", "docs/authority-registry.json")

    def test_valid_minimal_registry_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_registry_repo(root, [self.valid_fact()])
            result = self.run_authority(root)
            self.assertEqual(result.returncode, 0, result.stdout)

    def test_wrong_fact_key_is_reported_as_missing_id(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fact = self.valid_fact()
            fact["fact"] = fact.pop("id")
            self.write_registry_repo(root, [fact])
            result = self.run_authority(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("缺少必需键", result.stdout)
            self.assertIn("id", result.stdout)

    def test_duplicate_fact_id_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_registry_repo(root, [self.valid_fact(), self.valid_fact()])
            result = self.run_authority(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("重复定义", result.stdout)

    def test_self_repo_registry_passes(self) -> None:
        result = run_script("check_doc_authority.py", "--root", str(ROOT), "--registry", "docs/authority-registry.json")
        self.assertEqual(result.returncode, 0, result.stdout)


class SkillRepoLayoutTests(unittest.TestCase):
    """check_skill_repo_layout.py：分发侧 SKILL.md 容器命名机械契约（CR-0035）。"""

    def make_repo(self, root: Path, files: list[str]) -> None:
        for rel in files:
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("x\n", encoding="utf-8")

    def run_layout(self, root: Path, *extra_args: str) -> subprocess.CompletedProcess[str]:
        return run_script("check_skill_repo_layout.py", "--repo", str(root), *extra_args)

    def test_top_level_skills_container_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_repo(root, ["skills/foo/SKILL.md"])
            result = self.run_layout(root)
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("skills/", result.stdout)

    def test_monorepo_plugin_skills_container_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_repo(root, ["plugins/p/skills/bar/SKILL.md", "skills/foo/SKILL.md"])
            result = self.run_layout(root)
            self.assertEqual(result.returncode, 0, result.stdout)

    def test_singular_skill_container_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_repo(root, ["skill/foo/SKILL.md"])
            result = self.run_layout(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("skill/foo/SKILL.md", result.stdout)
            self.assertIn("skills/", result.stdout)

    def test_custom_container_name_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_repo(root, ["my-skills/foo/SKILL.md"])
            result = self.run_layout(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("my-skills/foo/SKILL.md", result.stdout)

    def test_root_level_skill_md_fails_with_waiver_hint(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_repo(root, ["SKILL.md"])
            result = self.run_layout(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("root-is-skill", result.stdout)
            self.assertIn("豁免", result.stdout)

    def test_allow_root_is_skill_exempts_only_root_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_repo(root, ["SKILL.md"])
            result = self.run_layout(root, "--allow-root-is-skill")
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("显式豁免", result.stdout)
            self.assertIn("checker 不验证决策内容", result.stdout)

    def test_allow_root_is_skill_does_not_exempt_bad_containers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_repo(root, ["SKILL.md", "skill/foo/SKILL.md"])
            result = self.run_layout(root, "--allow-root-is-skill")
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("skill/foo/SKILL.md", result.stdout)
            self.assertIn("root-is-skill 文件因 --allow-root-is-skill 被显式豁免", result.stdout)

    def test_allow_root_is_skill_with_compliant_skills_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_repo(root, ["SKILL.md", "skills/foo/SKILL.md"])
            result = self.run_layout(root, "--allow-root-is-skill")
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("1 个分发侧 SKILL.md 位于复数 skills/ 容器下", result.stdout)
            self.assertIn("1 个 root-is-skill", result.stdout)

    def test_dotdir_consumption_locations_excluded(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_repo(root, [
                ".devin/skills/x/SKILL.md",
                ".claude/skills/y/SKILL.md",
                "skills/foo/SKILL.md",
            ])
            result = self.run_layout(root)
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertNotIn(".devin", result.stdout)

    def test_dependency_dirs_excluded(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_repo(root, [
                "node_modules/pkg/skill/foo/SKILL.md",
                "skills/foo/SKILL.md",
            ])
            result = self.run_layout(root)
            self.assertEqual(result.returncode, 0, result.stdout)

    def test_empty_repo_vacuous_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = self.run_layout(Path(tmp))
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("vacuous pass", result.stdout)

    def test_dotdir_only_repo_vacuous_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_repo(root, [".devin/skills/x/SKILL.md"])
            result = self.run_layout(root)
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("vacuous pass", result.stdout)

    def test_self_repo_is_compliant(self) -> None:
        result = self.run_layout(ROOT)
        self.assertEqual(result.returncode, 0, result.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
