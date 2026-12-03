#!/usr/bin/env python3
"""install.sh / install.ps1 的行为测试。

覆盖关键边界：中文/Unicode 路径、copy 独立副本（互不影响）、link 共享同源（一改全改）、
已存在目标拒绝覆盖、--force 备份、dry-run 不写盘、摘除旧 link 时不得顺链删除源内容。
仅使用临时目录，不影响真实仓库与真实 runtime。
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALL_SH = ROOT / "install.sh"
INSTALL_PS1 = ROOT / "install.ps1"

BASH = shutil.which("bash")
POWERSHELL = (
    shutil.which("pwsh")
    or shutil.which("powershell")
    or shutil.which("powershell.exe")
)


def make_source(base: Path) -> Path:
    """构造小型合成 skill 源（含中文文件名与中文内容）。"""
    src = base / "源 skill 目录"
    (src / "子目录").mkdir(parents=True)
    (src / "SKILL.md").write_text("# 合成 skill\n中文内容\n", encoding="utf-8")
    (src / "子目录" / "脚本.py").write_text("print('你好')\n", encoding="utf-8")
    return src


def shpath(p) -> str:
    """Git Bash 需要正斜杠路径；Unix 上是无害 no-op。"""
    return str(p).replace("\\", "/")


def run_sh(*args: str) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["MSYS"] = "winsymlinks:nativestrict"
    args = tuple(a.replace("\\", "/") if (":" in a or "\\" in a) else a for a in args)
    return subprocess.run(
        [BASH, shpath(INSTALL_SH), *args],
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )


def run_ps(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [POWERSHELL, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(INSTALL_PS1), *args],
        text=True,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )


def bash_symlink_permitted() -> bool:
    """探测当前 bash 环境能否创建 symlink（Windows 无开发者模式/管理员时不可）。"""
    if not BASH:
        return False
    probe = Path(tempfile.mkdtemp(prefix="symlink-probe-"))
    try:
        env = os.environ.copy()
        env["MSYS"] = "winsymlinks:nativestrict"
        proc = subprocess.run(
            [BASH, "-c", "ln -s probe-target probe-link && test -L probe-link"],
            cwd=str(probe), env=env,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        return proc.returncode == 0
    finally:
        shutil.rmtree(probe, ignore_errors=True)


BASH_SYMLINK_OK = bash_symlink_permitted()
LINK_SKIP = "当前平台禁止无权限创建 symlink（Windows 需开发者模式/管理员；Windows 上 link 由 install.ps1 junction 覆盖）"


@unittest.skipUnless(BASH, "需要 bash（Unix/macOS 或 Windows Git Bash）")
class InstallShTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="installer-test-"))
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))
        self.src = make_source(self.tmp)

    def test_copy_default_into_chinese_path(self):
        target = self.tmp / "技能 目录" / "agents-md-authoring"
        proc = run_sh("--target", str(target), "--source", str(self.src))
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertTrue((target / "SKILL.md").is_file())
        self.assertEqual((target / "子目录" / "脚本.py").read_text(encoding="utf-8"), "print('你好')\n")
        self.assertFalse(target.is_symlink(), "copy 模式不得产生符号链接")

    def test_copy_is_independent_snapshot(self):
        """copy 空间语义：安装后修改源目录，副本互不影响。"""
        target = self.tmp / "copy-independent"
        proc = run_sh("--target", str(target), "--source", str(self.src))
        self.assertEqual(proc.returncode, 0, proc.stdout)
        (self.src / "SKILL.md").write_text("已修改\n", encoding="utf-8")
        self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), "# 合成 skill\n中文内容\n")

    @unittest.skipUnless(BASH_SYMLINK_OK, LINK_SKIP)
    def test_link_propagates_source_changes(self):
        """link 空间语义：一改全改，runtime 实时消费源目录当前状态。"""
        target = self.tmp / "link-target"
        proc = run_sh("--target", str(target), "--source", str(self.src), "--mode", "link")
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertTrue(target.is_symlink())
        (self.src / "SKILL.md").write_text("link 即时生效\n", encoding="utf-8")
        self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), "link 即时生效\n")

    def test_existing_nonempty_target_refused(self):
        target = self.tmp / "occupied"
        target.mkdir()
        (target / "用户文件.txt").write_text("不可丢\n", encoding="utf-8")
        proc = run_sh("--target", str(target), "--source", str(self.src))
        self.assertNotEqual(proc.returncode, 0, "已存在非空目标必须默认拒绝")
        self.assertTrue((target / "用户文件.txt").is_file(), "拒绝时不得破坏已有内容")

    def test_force_creates_backup(self):
        target = self.tmp / "force-target"
        target.mkdir()
        (target / "旧文件.txt").write_text("旧内容\n", encoding="utf-8")
        proc = run_sh("--target", str(target), "--source", str(self.src), "--force")
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertTrue((target / "SKILL.md").is_file(), "force 后应安装新内容")
        backups = list(self.tmp.glob("force-target.backup-*"))
        self.assertTrue(backups, "force 必须先生成备份")
        self.assertTrue((backups[0] / "旧文件.txt").is_file(), "备份必须保留旧内容")

    def test_dry_run_writes_nothing(self):
        target = self.tmp / "dry-run-target"
        proc = run_sh("--target", str(target), "--source", str(self.src), "--dry-run")
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertFalse(target.exists(), "dry-run 不得写盘")

    @unittest.skipUnless(BASH_SYMLINK_OK, LINK_SKIP)
    def test_replacing_link_never_deletes_source(self):
        """ junction/symlink 递归删除陷阱：force 覆盖已有 link 时源内容必须完好。"""
        target = self.tmp / "link-replace"
        proc = run_sh("--target", str(target), "--source", str(self.src), "--mode", "link")
        self.assertEqual(proc.returncode, 0, proc.stdout)
        # 用 force 把 link 目标覆盖为 copy
        proc2 = run_sh("--target", str(target), "--source", str(self.src), "--force")
        self.assertEqual(proc2.returncode, 0, proc2.stdout)
        self.assertTrue((self.src / "SKILL.md").is_file(), "源目录内容不得被顺链删除")
        self.assertTrue((self.src / "子目录" / "脚本.py").is_file(), "源子目录内容不得被顺链删除")

    def test_missing_target_arg_fails(self):
        proc = run_sh("--source", str(self.src))
        self.assertNotEqual(proc.returncode, 0)

    def test_path_with_spaces_and_unicode(self):
        target = self.tmp / "用户 目录/带空格" / "skill 副本"
        proc = run_sh("--target", str(target), "--source", str(self.src))
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertTrue((target / "SKILL.md").is_file())


@unittest.skipUnless(POWERSHELL and os.name == "nt", "需要 Windows PowerShell")
class InstallPs1Test(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="installer-ps-test-"))
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))
        self.src = make_source(self.tmp)

    def test_copy_into_chinese_path(self):
        target = self.tmp / "技能 目录" / "agents-md-authoring"
        proc = run_ps("-Target", str(target), "-Source", str(self.src))
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertTrue((target / "SKILL.md").is_file())
        self.assertTrue((target / "子目录" / "脚本.py").is_file())

    def test_junction_link_mode(self):
        target = self.tmp / "junction-target"
        proc = run_ps("-Target", str(target), "-Source", str(self.src), "-Mode", "link")
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertTrue(target.exists())
        (self.src / "SKILL.md").write_text("一改全改\n", encoding="utf-8")
        self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), "一改全改\n")

    def test_force_over_junction_keeps_source(self):
        """Windows junction 递归删除陷阱：force 摘除 junction 时源目录必须完好。"""
        target = self.tmp / "junction-replace"
        proc = run_ps("-Target", str(target), "-Source", str(self.src), "-Mode", "link")
        self.assertEqual(proc.returncode, 0, proc.stdout)
        proc2 = run_ps("-Target", str(target), "-Source", str(self.src), "-Force")
        self.assertEqual(proc2.returncode, 0, proc2.stdout)
        self.assertTrue((self.src / "SKILL.md").is_file(), "源目录内容不得被顺 junction 删除")
        self.assertTrue((self.src / "子目录" / "脚本.py").is_file())

    def test_existing_nonempty_refused(self):
        target = self.tmp / "ps-occupied"
        target.mkdir()
        (target / "用户文件.txt").write_text("不可丢\n", encoding="utf-8")
        proc = run_ps("-Target", str(target), "-Source", str(self.src))
        self.assertNotEqual(proc.returncode, 0, "已存在非空目标必须默认拒绝")
        self.assertTrue((target / "用户文件.txt").is_file())


if __name__ == "__main__":
    unittest.main()
