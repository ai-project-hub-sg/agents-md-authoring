#!/usr/bin/env python3
"""check_pr_tracking 合成回归测试；不访问真实 GitHub。"""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "agents-md-authoring" / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))
SCRIPT = SCRIPTS / "check_pr_tracking.py"

spec = importlib.util.spec_from_file_location("check_pr_tracking", SCRIPT)
assert spec and spec.loader
cpt = importlib.util.module_from_spec(spec)
sys.modules["check_pr_tracking"] = cpt
spec.loader.exec_module(cpt)


def write_cr(root: Path, number: str, tracking: str) -> None:
    changes = root / "docs" / "changes"
    changes.mkdir(parents=True, exist_ok=True)
    (changes / f"CR-{number}.md").write_text(
        f"# CR-{number}\n\n- 状态：approved\n- 执行追踪：{tracking}\n",
        encoding="utf-8",
    )


def evaluate(root: Path, title: str, body: str, api: dict[str, tuple[str, object]] | None = None):
    result, infos = cpt.evaluate_local(root, title, body)

    def fetch(_slug: str, path: str, _token: str):
        assert api is not None
        return api.get(path, ("not-found", {}))

    if api is not None:
        cpt.verify_issues(result, infos, "owner/repo", "synthetic-token", fetch)
    return result


class PRTrackingLocalTests(unittest.TestCase):
    def test_no_cr_reference_is_not_applicable(self):
        with tempfile.TemporaryDirectory() as td:
            result = evaluate(Path(td), "docs: ordinary change", "普通 PR。")
        self.assertTrue(result.not_applicable)
        self.assertTrue(result.ok)
        self.assertEqual(result.needs_review, [])

    def test_cr_reference_without_tracking_declaration_hard_fails(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_cr(root, "0029", "#42")
            result = evaluate(root, "feat: implement CR-0029", "## 内容\n\nRefs: CR-0029\n")
        self.assertFalse(result.ok)
        self.assertTrue(any("没有机器可解析" in item for item in result.hard_failures))

    def test_refs_issue_alone_is_not_formal_declaration(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_cr(root, "0029", "#42")
            result = evaluate(root, "feat: implement CR-0029", "Refs: CR-0029, #42\n")
        self.assertFalse(result.ok)
        self.assertTrue(any("没有机器可解析" in item for item in result.hard_failures))

    def test_code_block_and_html_comment_examples_are_not_declarations(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_cr(root, "0029", "#42")
            body = """Refs: CR-0029

```markdown
Tracking issue: #42
```
<!-- Tracking issue: #42 -->
"""
            result = evaluate(root, "feat: implement CR-0029", body)
        self.assertFalse(result.ok)
        self.assertTrue(any("没有机器可解析" in item for item in result.hard_failures))

    def test_inline_code_declaration_still_counts(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_cr(root, "0029", "#42")
            body = """## 执行追踪

`Tracking issue: #42`
"""
            result = evaluate(root, "feat: implement `CR-0029`", body)
        self.assertEqual(result.cr_refs, ["CR-0029"])
        self.assertEqual(result.declared_issues, [42])

    def test_matching_declaration_passes_local_evaluation(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_cr(root, "0029", "#42")
            result = evaluate(root, "feat: implement CR-0029", "## 执行追踪\n\nTracking issue: #42\n")
        self.assertTrue(result.ok)
        self.assertEqual(result.declared_issues, [42])
        self.assertEqual(result.needs_review, [])

    def test_mismatched_issue_hard_fails(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_cr(root, "0029", "#42")
            result = evaluate(root, "feat: implement CR-0029", "Tracking issue: #40\n")
        self.assertFalse(result.ok)
        self.assertTrue(any("#40" in item and "#42" in item for item in result.hard_failures))

    def test_multiple_crs_may_share_umbrella_issue(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_cr(root, "0029", "#42")
            write_cr(root, "0030", "#42")
            result = evaluate(root, "feat: implement CR-0029 and CR-0030", "Tracking issue: #42\n")
        self.assertTrue(result.ok)
        self.assertEqual(result.needs_review, [])

    def test_multiple_crs_with_distinct_issues_are_needs_review_not_hard_fail(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_cr(root, "0029", "#42")
            write_cr(root, "0030", "#45")
            result = evaluate(root, "feat: implement CR-0029 and CR-0030", "Tracking issue: #42\n")
        self.assertTrue(result.ok)
        self.assertTrue(any("多个不同 tracking issue" in item for item in result.needs_review))

    def test_conflicting_declarations_are_needs_review_not_hard_fail(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_cr(root, "0029", "#42")
            result = evaluate(root, "feat: implement CR-0029", "Tracking issue: #42\n\nTracking issue: #45\n")
        self.assertTrue(result.ok)
        self.assertTrue(any("多个不同 tracking issue 声明" in item for item in result.needs_review))

    def test_missing_cr_file_is_needs_review_not_hard_fail(self):
        with tempfile.TemporaryDirectory() as td:
            result = evaluate(Path(td), "feat: implement CR-0029", "Tracking issue: #42\n")
        self.assertTrue(result.ok)
        self.assertTrue(any("找不到对应 CR 文件" in item for item in result.needs_review))

    def test_exemption_contradiction_is_needs_review(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_cr(root, "0029", "#42")
            result = evaluate(root, "feat: implement CR-0029", "Tracking issue: not needed\n")
        self.assertTrue(result.ok)
        self.assertTrue(any("豁免" in item for item in result.needs_review))


class PRTrackingApiTests(unittest.TestCase):
    def evaluate_with_api(self, root: Path, body: str, api: dict[str, tuple[str, object]]):
        return evaluate(root, "feat: implement CR-0029", body, api)

    def test_nonexistent_issue_hard_fails(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_cr(root, "0029", "#42")
            result = self.evaluate_with_api(root, "Tracking issue: #42\n", {"/issues/42": ("not-found", {})})
        self.assertFalse(result.ok)
        self.assertTrue(any("不存在" in item for item in result.hard_failures))

    def test_pr_number_used_as_tracking_issue_hard_fails(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_cr(root, "0029", "#42")
            api = {"/issues/42": ("ok", {"state": "open", "pull_request": {}})}
            result = self.evaluate_with_api(root, "Tracking issue: #42\n", api)
        self.assertFalse(result.ok)
        self.assertTrue(any("实际指向 PR" in item for item in result.hard_failures))

    def test_closed_tracking_issue_hard_fails(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_cr(root, "0029", "#42")
            api = {"/issues/42": ("ok", {"state": "closed"})}
            result = self.evaluate_with_api(root, "Tracking issue: #42\n", api)
        self.assertFalse(result.ok)
        self.assertTrue(any("已 closed" in item for item in result.hard_failures))

    def test_open_issue_passes(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_cr(root, "0029", "#42")
            api = {"/issues/42": ("ok", {"state": "open"})}
            result = self.evaluate_with_api(root, "Tracking issue: #42\n", api)
        self.assertTrue(result.ok, result.hard_failures)
        self.assertEqual(result.unavailable, [])

    def test_api_unavailable_is_not_hard_fail(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_cr(root, "0029", "#42")
            api = {"/issues/42": ("HTTP 429 rate-limit-or-permission", {})}
            result = self.evaluate_with_api(root, "Tracking issue: #42\n", api)
        self.assertTrue(result.ok)
        self.assertTrue(any("不可用" in item for item in result.unavailable))


class PRTrackingCliTests(unittest.TestCase):
    def test_json_output_and_token_not_printed_without_network(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_cr(root, "0029", "#42")
            body = root / "body.md"
            body.write_text("Tracking issue: #42\n", encoding="utf-8")
            env = os.environ.copy()
            env["GITHUB_TOKEN"] = "synthetic-secret-token"
            env.pop("GH_TOKEN", None)
            env.pop("GITHUB_REPOSITORY", None)
            proc = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--repo-root", str(root),
                    "--title", "feat: CR-0029",
                    "--body-file", str(body),
                    "--format", "json",
                ],
                text=True,
                encoding="utf-8",
                errors="replace",
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
            )
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertNotIn("synthetic-secret-token", proc.stdout)
        payload = json.loads(proc.stdout)
        self.assertTrue(payload["unavailable"])
        self.assertTrue(payload["ok"])

    def test_event_path_supplies_title_and_body(self):
        event = {
            "pull_request": {
                "number": 1,
                "title": "feat: implement CR-0029",
                "body": "## 执行追踪\n\nTracking issue: #42\n",
            }
        }
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_cr(root, "0029", "#42")
            event_path = root / "event.json"
            event_path.write_text(json.dumps(event), encoding="utf-8")
            title, body, number = cpt.read_event_pr(event_path)
        self.assertEqual(number, 1)
        self.assertIn("CR-0029", title)
        self.assertIn("#42", body)


if __name__ == "__main__":
    unittest.main(verbosity=2)
