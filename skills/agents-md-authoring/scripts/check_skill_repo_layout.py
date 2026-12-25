#!/usr/bin/env python3
"""检查 skill 源仓库分发侧 SKILL.md 布局：容器目录必须命名为复数 skills/。

权威解释见 references/required-files.md「skill 源仓库布局」小节；本脚本只判定
机械事实，不替代语义判断。契约（governance contract item `skill.repo-layout`）：

- 扫描仓库内分发侧 SKILL.md；排除点目录（.git、.devin/skills、.claude/skills 等
  runtime/项目本地消费位置——那些布局由各 runtime 规定）与常见依赖/构建目录。
- 每个分发侧 SKILL.md 的祖父目录必须命名为复数 skills，即路径形态
  <任意前缀>/skills/<name>/SKILL.md；顶层 skills/<name>/ 与 monorepo 内
  plugins/<p>/skills/<name>/ 均合规。
- 仓库根级 SKILL.md（root-is-skill 模式）按不合规失败并输出取舍说明；
  刻意选择该模式的项目可在项目化接入时显式传入 `--allow-root-is-skill` 豁免；
  该豁免只覆盖 root-is-skill，不覆盖单数/自定义容器，也不替代项目治理中的决策记录。
- 仓库内无分发侧 SKILL.md 时 vacuous pass（非 skill 仓库或尚无产物）。

退出码：0 合规或无分发侧证据；1 存在布局错误；2 参数/环境错误。
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from _console_output import configure_stdio_utf8

# 常见依赖/构建产物目录：其中可能 vendored 携带 SKILL.md，不属于本仓库分发布局。
# 点目录（.git/.devin/.claude/.agents/.windsurf/.kiro/.codex/.venv 等）按点前缀统一排除，
# 覆盖全部 runtime/项目本地消费位置，不逐个枚举。
EXCLUDED_DIR_NAMES = {
    "node_modules",
    "vendor",
    "__pycache__",
    "dist",
    "build",
    "site-packages",
}


def is_excluded_component(component: str) -> bool:
    return component.startswith(".") or component in EXCLUDED_DIR_NAMES


def iter_distribution_skill_files(repo: Path) -> list[Path]:
    """枚举分发侧 SKILL.md（相对仓库根）；点目录与依赖/构建目录整体剪枝。"""
    found: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(repo):
        dirnames[:] = sorted(d for d in dirnames if not is_excluded_component(d))
        if "SKILL.md" in filenames:
            found.append((Path(dirpath) / "SKILL.md").relative_to(repo))
    return sorted(found)


def evaluate_layout(rel: Path) -> str | None:
    """返回违规原因；合规返回 None。

    机械不变量：SKILL.md 的父目录是技能名 <name>，祖父目录必须恰为复数 `skills`。
    """
    parts = rel.parts
    # parts 形如 (..., <container>, <name>, "SKILL.md")；根级 SKILL.md 只有 ("SKILL.md",)
    if len(parts) < 2:
        return (
            "仓库根级 SKILL.md（root-is-skill 模式）：与 bare skills 仓库/plugin/跨 agent 安装器等"
            "标准消费路径不兼容；如系刻意选择，请在项目化接入时传入显式豁免参数 --allow-root-is-skill 并记录决策"
        )
    if len(parts) < 3:
        return (
            f"SKILL.md 位于 `{parts[0]}/` 下，缺少技能名目录层级；"
            "合规形态为 <任意前缀>/skills/<name>/SKILL.md"
        )
    grandparent = parts[-3]
    if grandparent != "skills":
        return (
            f"容器目录 `{grandparent}/` 不是复数 `skills/`；"
            "skill 源仓库分发侧技能目录必须放在复数 skills/ 容器下"
            "（顶层 skills/<name>/ 或发行单元内 plugins/<p>/skills/<name>/ 均合规）"
        )
    return None


def main() -> int:
    configure_stdio_utf8()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", "--repo-root", dest="repo_root", default=".", help="仓库根目录，默认当前目录")
    parser.add_argument(
        "--allow-root-is-skill",
        action="store_true",
        help="显式项目化豁免仓库根级 SKILL.md；仅豁免 root-is-skill，不豁免单数/自定义容器。豁免决策仍须按项目治理记录",
    )
    args = parser.parse_args()

    repo = Path(args.repo_root).resolve()
    if not repo.is_dir():
        print(f"skill repo layout 检查失败：仓库根目录不存在：{repo}")
        return 2

    skill_files = iter_distribution_skill_files(repo)
    if not skill_files:
        print("[OK] skill repo layout：仓库内无分发侧 SKILL.md（非 skill 仓库或尚无产物），vacuous pass")
        return 0

    violations: list[tuple[Path, str]] = []
    exempted_root_files: list[Path] = []
    for rel in skill_files:
        reason = evaluate_layout(rel)
        if reason and len(rel.parts) == 1 and args.allow_root_is_skill:
            exempted_root_files.append(rel)
            continue
        if reason:
            violations.append((rel, reason))

    if violations:
        print(f"[FAIL] skill repo layout：{len(violations)} 处分发侧 SKILL.md 布局不合规")
        for rel, reason in violations:
            print(f"  - {rel.as_posix()}")
            print(f"      {reason}")
        if exempted_root_files:
            print(f"[WARN] 另有 {len(exempted_root_files)} 个 root-is-skill 文件因 --allow-root-is-skill 被显式豁免")
        print("规范权威：references/required-files.md「skill 源仓库布局」；整改通常涉及 git mv 更名、"
              "引用原子更新与 link 安装重建")
        return 1

    compliant_count = len(skill_files) - len(exempted_root_files)
    if exempted_root_files:
        print(
            f"[OK] skill repo layout：{compliant_count} 个分发侧 SKILL.md 位于复数 skills/ 容器下；"
            f"{len(exempted_root_files)} 个 root-is-skill 经 --allow-root-is-skill 显式豁免"
        )
        print("豁免只覆盖仓库根级 SKILL.md；豁免决策与证据归属项目治理记录，checker 不验证决策内容")
    else:
        print(f"[OK] skill repo layout：{len(skill_files)} 个分发侧 SKILL.md 均位于复数 skills/ 容器下")
    return 0


if __name__ == "__main__":
    sys.exit(main())
