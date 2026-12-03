#!/usr/bin/env python3
"""检查文档生命周期一致性：只检查仓库内部可以证明的矛盾，不判断外部世界事实。

覆盖（CR-0011 小节 A）：
1. CR 文件状态枚举合法（proposed/approved/rejected/superseded）。
2. CR 文件写"待建 D-xxxx"但该决策已存在于 DECISIONS.md → 交叉引用失步。
3. docs/ 中引用的 D-xxxx 必须在 DECISIONS.md 中存在；引用的 CR-xxxx 必须有对应文件。

非目标：不检查 PR/issue/CI 等外部状态（权威在 GitHub，现场查询而非文档推断）。
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

CR_STATUS_ENUM = {"proposed", "approved", "rejected", "superseded"}
CR_FILE_RE = re.compile(r"^CR-(\d{4})\.md$")
CR_REF_RE = re.compile(r"\bCR-(\d{4})\b")
# 跨项目引用约定：写作 `<项目>:D-xxxx`（如 gh-token-broker:D-0019），冒号/词字符前缀的不视为本仓库引用
D_REF_RE = re.compile(r"(?<![:\w])D-(\d{4})\b")
STATUS_LINE_RE = re.compile(r"^-\s*状态：(\S+)", re.M)
PENDING_DECISION_RE = re.compile(r"待建\s*(?:D-(\d{4}))?")


def collect_defined_decisions(decisions_text: str) -> set[str]:
    return set(D_REF_RE.findall(decisions_text))


def check_repo(root: Path) -> list[str]:
    errors: list[str] = []
    docs = root / "docs"
    changes = docs / "changes"
    decisions_file = docs / "DECISIONS.md"

    if not decisions_file.exists():
        return [f"缺少 {decisions_file}，无法检查决策引用"]
    decisions_text = decisions_file.read_text(encoding="utf-8")
    defined_decisions = collect_defined_decisions(decisions_text)

    cr_files = sorted(changes.glob("CR-*.md")) if changes.exists() else []
    existing_crs = {m.group(1) for f in cr_files if (m := CR_FILE_RE.match(f.name))}

    # 1+2. CR 文件自身：状态枚举 + 待建决策交叉引用
    for cr_file in cr_files:
        text = cr_file.read_text(encoding="utf-8")
        rel = cr_file.relative_to(root)
        statuses = STATUS_LINE_RE.findall(text)
        if not statuses:
            errors.append(f"{rel}: 缺少 `- 状态：` 行")
        else:
            status = statuses[0].strip().rstrip("。")
            if status not in CR_STATUS_ENUM:
                errors.append(f"{rel}: 状态 {status!r} 不在枚举 {sorted(CR_STATUS_ENUM)}")
        for match in re.finditer(r"^-\s*关联决策[：:]\s*待建\s*D-(\d{4})\s*$", text, re.M):
            if match.group(1) in defined_decisions:
                errors.append(
                    f"{rel}: 写“待建 D-{match.group(1)}”但该决策已存在于 DECISIONS.md——交叉引用失步"
                )

    # 3. docs/ 内引用存在性（排除 changes 历史档案对自身语境的描述仍适用同一规则：
    #    引用不存在的编号在任何文档中都是错误）
    scan_files = list(docs.rglob("*.md")) if docs.exists() else []
    for doc in scan_files:
        text = doc.read_text(encoding="utf-8")
        rel = doc.relative_to(root)
        for num in sorted(set(D_REF_RE.findall(text)) - defined_decisions):
            errors.append(f"{rel}: 引用 D-{num} 但 DECISIONS.md 中不存在")
        if CR_REF_RE.search(text):
            for num in sorted(set(CR_REF_RE.findall(text)) - existing_crs):
                errors.append(f"{rel}: 引用 CR-{num} 但 docs/changes/CR-{num}.md 不存在")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="仓库根目录")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    errors = check_repo(root)
    if errors:
        for error in errors:
            print(f"[FAIL] {error}")
        return 1
    print("[OK] 文档生命周期一致性检查通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
