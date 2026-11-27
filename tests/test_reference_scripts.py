#!/usr/bin/env python3
"""本仓库 reference scripts 的轻量行为测试；仅使用临时目录，不影响真实仓库。"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skill" / "agents-md-authoring" / "scripts"


def load_module(name: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {name}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_script(name: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / name), *args],
        text=True,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )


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


if __name__ == "__main__":
    unittest.main(verbosity=2)
