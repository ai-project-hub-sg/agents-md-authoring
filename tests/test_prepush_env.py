#!/usr/bin/env python3
"""check_prepush 环境净化回归测试。

独立文件原因：prepush 修复需要与 CR-0014 的测试变更解耦提交；
该回归直接覆盖 hook GIT_* 泄漏污染真实仓库的事故。
"""
from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "agents-md-authoring" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import check_prepush  # noqa: E402


class PrepushEnvSanitizeTests(unittest.TestCase):

    def test_git_env_leak_is_sanitized(self):
        """hook 注入的 GIT_DIR 等变量不得泄漏进子进程。

        回归：真实事故——pre-push hook 环境下合成仓库的 git init/branch/commit
        被重定向到真实仓库，污染 refs 与 config。
        """
        with mock.patch.dict(os.environ, {"GIT_DIR": "/nonexistent-contamination",
                                          "GIT_WORK_TREE": "/nonexistent-contamination"}):
            env = check_prepush.sanitized_env()
            self.assertNotIn("GIT_DIR", env)
            self.assertNotIn("GIT_WORK_TREE", env)
            with tempfile.TemporaryDirectory() as td:
                code, _out = check_prepush.run(
                    ["git", "init", "-q", "--bare", str(Path(td) / "r.git")], Path(td))
                self.assertEqual(code, 0, "污染环境下净化后 git init 必须作用于目标目录")


if __name__ == '__main__':
    unittest.main(verbosity=2)
