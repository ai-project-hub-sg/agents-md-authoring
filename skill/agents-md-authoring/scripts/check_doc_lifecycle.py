#!/usr/bin/env python3
"""检查文档生命周期一致性：只检查仓库内部可以证明的矛盾，不判断外部世界事实。

覆盖（CR-0011 小节 A，CR-0014 增补第 3/4 项）：
1. CR 文件状态枚举合法（proposed/approved/rejected/superseded）。
2. CR 文件写"待建 D-xxxx"但该决策已存在于 DECISIONS.md → 交叉引用失步。
3. DECISIONS.md 中的 D-xxxx heading 不得重复，状态必须在 proposed/approved/rejected/superseded 枚举内；
   docs/ 中引用的 D-xxxx 必须作为 DECISIONS.md heading 存在；引用的 CR-xxxx 必须有对应文件。
4. 若 docs/TEST_PLAN.md 使用 `T-xxxx` 表格编号，编号不得重复；不强制下游项目采用 T 编号。

非目标：不检查 PR/issue/CI 等外部状态（权威在 GitHub，现场查询而非文档推断）。
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

CR_STATUS_ENUM = {"proposed", "approved", "rejected", "superseded"}
DECISION_STATUS_ENUM = {"proposed", "approved", "rejected", "superseded"}
CR_FILE_RE = re.compile(r"^CR-(\d{4})\.md$")
CR_REF_RE = re.compile(r"\bCR-(\d{4})\b")
# 跨项目引用约定：写作 `<项目>:D-xxxx`（如 gh-token-broker:D-0019），冒号/词字符前缀的不视为本仓库引用
D_REF_RE = re.compile(r"(?<![:\w])D-(\d{4})\b")
DECISION_HEADING_RE = re.compile(r"^###\s*D-(\d{4})\b", re.M)
STATUS_LINE_RE = re.compile(r"^-\s*状态：(\S+)", re.M)
PENDING_DECISION_RE = re.compile(r"待建\s*(?:D-(\d{4}))?")
TEST_ID_ROW_RE = re.compile(r"^\|\s*(T-\d{4})\s*\|", re.M)
TRACKING_FIELD_RE = re.compile(r"^-\s*执行追踪：\s*(.*)$", re.M)
TRACKING_ISSUE_RE = re.compile(r"#\d+\b")

CR_TYPE_ENUM = {"feature", "fix", "process", "docs", "refactor", "incident-followup"}
CR_REQUIRED_METADATA = ["状态", "类型", "关联决策", "创建日期", "执行追踪"]
CR_SECTION_ORDER = {
    "摘要": 10,
    "背景与问题": 20,
    "外部先例": 25,
    "目标": 30,
    "非目标": 40,
    "提案": 50,
    "设计细节": 55,
    "实施计划": 56,
    "范围": 60,
    "下游传播": 70,
    "影响、风险与回滚": 80,
    "替代方案": 90,
    "未决问题": 95,
    "验证": 100,
    "附录": 110,
}
CR_REQUIRED_SECTIONS = ["摘要", "背景与问题", "目标", "非目标", "提案", "范围", "下游传播", "影响、风险与回滚", "替代方案", "验证"]
CR_HEADING_RE = re.compile(r"^##\s+(.+?)\s*$", re.M)
CHECKBOX_LINE_RE = re.compile(r"^\s*[-*]\s+\[[ xX]\]", re.M)


def check_cr_format(text: str, rel: Path) -> list[str]:
    """检查新格式 CR 的机器可证明结构，不判断条件必备 section 的触发条件。"""
    errors: list[str] = []
    metadata_pos: list[int] = []
    for field in CR_REQUIRED_METADATA:
        match = re.search(rf"^-\s*{re.escape(field)}[：:]\s*(.*)$", text, re.M)
        if match is None:
            errors.append(f"{rel}: 新格式 CR 缺少 metadata `- {field}：`")
        else:
            metadata_pos.append(match.start())
            value = match.group(1).strip()
            if field == "类型" and value not in CR_TYPE_ENUM:
                errors.append(f"{rel}: 类型 {value!r} 不在枚举 {sorted(CR_TYPE_ENUM)}")
            if field == "创建日期" and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
                errors.append(f"{rel}: 创建日期必须是 YYYY-MM-DD")
    if len(metadata_pos) == len(CR_REQUIRED_METADATA) and metadata_pos != sorted(metadata_pos):
        errors.append(f"{rel}: metadata 必备字段顺序必须是 {'/'.join(CR_REQUIRED_METADATA)}")

    headings = [(m.group(1).strip(), m.start(), m.end()) for m in CR_HEADING_RE.finditer(text)]
    by_name = {name: (start, end) for name, start, end in headings if name in CR_SECTION_ORDER}
    for section in CR_REQUIRED_SECTIONS:
        if section not in by_name:
            errors.append(f"{rel}: 新格式 CR 缺少必备 section `## {section}`")
    ordered = sorted((start, name) for name, (start, _end) in by_name.items())
    ranks = [CR_SECTION_ORDER[name] for _start, name in ordered]
    if ranks != sorted(ranks):
        errors.append(f"{rel}: CR section 相对顺序不符合模板")
    if "实施计划" in by_name:
        start, end = by_name["实施计划"]
        following = [pos for _name, pos, _end in headings if pos > end]
        section_text = text[end:(min(following) if following else len(text))]
        if CHECKBOX_LINE_RE.search(section_text):
            errors.append(f"{rel}: `## 实施计划` 不得使用 Markdown checkbox")
    return errors


def decision_sections(decisions_text: str) -> list[tuple[str, str]]:
    matches = list(DECISION_HEADING_RE.finditer(decisions_text))
    sections: list[tuple[str, str]] = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(decisions_text)
        sections.append((match.group(1), decisions_text[match.start():end]))
    return sections


def collect_defined_decisions(decisions_text: str) -> set[str]:
    return {decision_id for decision_id, _section in decision_sections(decisions_text)}


def check_repo(root: Path, cr_format_start: int | None = None) -> list[str]:
    errors: list[str] = []
    docs = root / "docs"
    changes = docs / "changes"
    decisions_file = docs / "DECISIONS.md"

    if not decisions_file.exists():
        return [f"缺少 {decisions_file}，无法检查决策引用"]
    decisions_text = decisions_file.read_text(encoding="utf-8")
    sections = decision_sections(decisions_text)
    defined_decisions = {decision_id for decision_id, _section in sections}

    # 3a. DECISIONS 自身：D heading 是唯一索引键，状态枚举必须机器可读。
    seen_decisions: set[str] = set()
    for decision_id, section in sections:
        if decision_id in seen_decisions:
            errors.append(f"{decisions_file.relative_to(root)}: 决策编号 D-{decision_id} 重复")
        seen_decisions.add(decision_id)
        statuses = STATUS_LINE_RE.findall(section)
        if not statuses:
            errors.append(f"{decisions_file.relative_to(root)}: D-{decision_id} 缺少 `- 状态：` 行")
        else:
            status = statuses[0].strip().rstrip("。")
            if status not in DECISION_STATUS_ENUM:
                errors.append(
                    f"{decisions_file.relative_to(root)}: D-{decision_id} 状态 {status!r} 不在枚举 {sorted(DECISION_STATUS_ENUM)}"
                )

    cr_files = sorted(changes.glob("CR-*.md")) if changes.exists() else []
    existing_crs = {m.group(1) for f in cr_files if (m := CR_FILE_RE.match(f.name))}

    # 1+2. CR 文件自身：状态枚举 + 待建决策交叉引用
    proposed_crs: set = set()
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
        if statuses and statuses[0].strip().rstrip("。") == "proposed":
            proposed_crs.add(rel)
        for match in re.finditer(r"^-\s*关联决策[：:]\s*待建\s*D-(\d{4})\s*$", text, re.M):
            if match.group(1) in defined_decisions:
                errors.append(
                    f"{rel}: 写“待建 D-{match.group(1)}”但该决策已存在于 DECISIONS.md——交叉引用失步"
                )

        cr_match_for_format = CR_FILE_RE.match(cr_file.name)
        if cr_format_start is not None and cr_match_for_format and int(cr_match_for_format.group(1)) >= cr_format_start:
            errors.extend(check_cr_format(text, rel))

        # CR-0020 起 execution tracking 使用仓库内稳定字段。只硬检查 CR 编号 > 0020
        # 的新建 CR：该字段可在进入正式批准流程前向前修改，不需要改写 commit 历史。
        cr_match = CR_FILE_RE.match(cr_file.name)
        if cr_match and int(cr_match.group(1)) > 20:
            tracking_match = TRACKING_FIELD_RE.search(text)
            if tracking_match is None:
                errors.append(f"{rel}: CR 编号 > 0020，缺少 `- 执行追踪：` 字段")
            else:
                tracking_value = tracking_match.group(1).strip()
                if not tracking_value:
                    errors.append(f"{rel}: `执行追踪` 字段为空；应写 `#N` 或用户豁免及批准证据")
                elif "用户豁免" not in tracking_value and not TRACKING_ISSUE_RE.search(tracking_value):
                    errors.append(f"{rel}: `执行追踪` 字段不可解析；应包含 issue `#N` 或明确用户豁免")

    # 3. docs/ 内引用存在性（排除 changes 历史档案对自身语境的描述仍适用同一规则：
    #    引用不存在的编号在任何文档中都是错误）
    scan_files = list(docs.rglob("*.md")) if docs.exists() else []
    for doc in scan_files:
        text = doc.read_text(encoding="utf-8")
        rel = doc.relative_to(root)
        if rel in proposed_crs:
            text = re.sub(r"待建\s*D-\d{4}", "待建", text)
        for num in sorted(set(D_REF_RE.findall(text)) - defined_decisions):
            errors.append(f"{rel}: 引用 D-{num} 但 DECISIONS.md 中不存在")
        if CR_REF_RE.search(text):
            for num in sorted(set(CR_REF_RE.findall(text)) - existing_crs):
                errors.append(f"{rel}: 引用 CR-{num} 但 docs/changes/CR-{num}.md 不存在")

    # 4. TEST_PLAN 采用 T-xxxx 编号时，编号是索引键，不得重复。
    #    没有发现 T 编号时通过：是否采用该编号体系仍由项目自行选择。
    test_plan = docs / "TEST_PLAN.md"
    if test_plan.exists():
        test_ids = TEST_ID_ROW_RE.findall(test_plan.read_text(encoding="utf-8"))
        duplicates = sorted({test_id for test_id in test_ids if test_ids.count(test_id) > 1})
        for test_id in duplicates:
            errors.append(f"{test_plan.relative_to(root)}: 测试编号 {test_id} 重复")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="仓库根目录")
    parser.add_argument("--cr-format-start", type=int, default=None, help="从该 CR 编号起启用新格式结构检查；未配置时不启用")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    errors = check_repo(root, cr_format_start=args.cr_format_start)
    if errors:
        for error in errors:
            print(f"[FAIL] {error}")
        return 1
    print("[OK] 文档生命周期一致性检查通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
