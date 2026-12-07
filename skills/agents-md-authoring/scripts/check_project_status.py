#!/usr/bin/env python3
"""检查 PROJECT_STATUS 是否符合“活状态权威模型”。

PROJECT_STATUS 是状态索引、未决问题登记、事故记录和外部事实索引；它不是实时
dashboard，也不是例行验证流水账。脚本只检查仓库内可证明的反模式：

1. 人工控制基线不得写入外部实时状态或过渡执行状态；
2. 文件不得继续维护例行“验证快照/当前快照”结构；
3. 可选要求新模型必备 section 存在。

本脚本是参考实现；复制进目标项目后可按实际调整 section 名称和规则。
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from _console_output import configure_stdio_utf8

# 人工控制基线 section 中的禁用模式：(编译后的正则, 说明)
FORBIDDEN_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (
        re.compile(r"\b[0-9a-f]{40}\b"),
        "完整 git SHA：当前 HEAD/远端 SHA 是外部可变事实，应现场 `git rev-parse`/`git ls-remote` 查询",
    ),
    (
        re.compile(r"CI.{0,24}(通过|成功|失败|passed|success|failed|passing|failing)", re.IGNORECASE),
        "CI 结果断言：CI 当前 pass/fail 的权威是 CI 系统/commit Checks，不得写入人工控制基线",
    ),
    (
        re.compile(r"(通过|成功|失败|passed|success|failed|passing|failing).{0,24}\bCI\b", re.IGNORECASE),
        "CI 结果断言：CI 当前 pass/fail 的权威是 CI 系统/commit Checks，不得写入人工控制基线",
    ),
    (
        re.compile(r"(远端|远程|remote|origin)\S{0,12}(当前|目前)(为|是|：|:)", re.IGNORECASE),
        "远端当前值断言：远端 SHA/状态必须现场查询，不得写成静态当前值",
    ),
    (
        re.compile(r"(分支保护|branch\s*protection).{0,24}(已启用|已配置|已开启|enabled|enforced|active)", re.IGNORECASE),
        "分支保护当前配置断言：平台配置是外部事实，仓库内只记录政策要求和带时间的历史核验",
    ),
    (
        re.compile(r"(待|等待|尚未|未)\s*(commit|push|创建\s*PR|PR|merge|合并|CI)", re.IGNORECASE),
        "过渡执行状态：待 commit/push/PR/merge/CI 属于执行事实，应查 git/GitHub/tracking issue",
    ),
    (
        re.compile(r"(已|已经)\s*(push|merge|合并|创建\s*PR)", re.IGNORECASE),
        "过渡执行状态：已 push/merge/PR 属于执行事实，权威在 git/GitHub，不写人工控制基线",
    ),
    (
        re.compile(r"(分支|worktree|工作树).{0,16}(存在|clean|干净|ahead|behind)", re.IGNORECASE),
        "本地 worktree/branch 实时状态：必须现场运行 git status/branch/worktree list 查询",
    ),
    (
        re.compile(r"open\s+(PR|issue).{0,16}(\d+|数量|当前)", re.IGNORECASE),
        "open PR/issue 数量或当前状态是平台外部事实，只写查询入口",
    ),
]

REQUIRED_SECTIONS = [
    "状态使用规则",
    "人工控制基线",
    "外部可变事实索引",
    "验证证据入口",
    "未决问题",
    "事故记录",
]

LEGACY_SECTIONS = ["当前快照", "验证快照"]
LEGACY_VALIDATION_TABLE_RE = re.compile(r"^\|\s*时间\s*\|\s*命令\s*\|\s*结果\s*\|", re.M)


def extract_section(text: str, section_name: str) -> tuple[int, str] | None:
    """提取 `## <section_name>` 标题到下一个二级标题之间的内容。返回 (起始行号, 内容)。"""
    lines = text.splitlines()
    start = None
    for index, line in enumerate(lines):
        heading = line.strip()
        if heading.startswith("## ") and section_name in heading:
            start = index
            break
    if start is None:
        return None
    end = len(lines)
    for index in range(start + 1, len(lines)):
        if lines[index].strip().startswith("## "):
            end = index
            break
    return start + 1, "\n".join(lines[start:end])


def scan_snapshot(text: str, section_name: str = "人工控制基线") -> list[str]:
    """扫描人工控制基线中的外部实时状态/过渡执行状态。保留旧函数名便于脚本复用。"""
    errors: list[str] = []
    extracted = extract_section(text, section_name)
    if extracted is None:
        errors.append(f"找不到 `## {section_name}` section；无法验证基线是否写入外部实时状态或过渡执行状态")
        return errors
    start_line, content = extracted
    for offset, line in enumerate(content.splitlines()):
        lineno = start_line + offset
        for pattern, reason in FORBIDDEN_PATTERNS:
            if pattern.search(line):
                errors.append(f"第 {lineno} 行命中禁用表述：{reason}。行内容：{line.strip()[:80]}")
    return errors


def scan_legacy_structure(text: str) -> list[str]:
    """检查旧模型残留。旧内容可留在 git 历史，不应继续作为当前文件结构维护。"""
    errors: list[str] = []
    for section in LEGACY_SECTIONS:
        extracted = extract_section(text, section)
        if extracted is not None:
            lineno, _content = extracted
            errors.append(
                f"第 {lineno} 行仍存在 `## {section}` section：例行当前快照/验证快照机制已取消；"
                "验证证据应放 commit message、PR body、CI Checks、incident 或 release 材料"
            )
    if LEGACY_VALIDATION_TABLE_RE.search(text):
        errors.append(
            "发现例行验证流水表（时间/命令/结果）：不要把每次成功验证复制到 PROJECT_STATUS；"
            "失败或需后续处置的验证问题放事故记录/未决问题"
        )
    return errors


def scan_open_questions(text: str) -> list[str]:
    errors: list[str] = []
    extracted = extract_section(text, "未决问题")
    if extracted is None:
        return errors
    start_line, content = extracted
    for offset, line in enumerate(content.splitlines()):
        if line.startswith('| Q-') and line.rstrip().endswith('| resolved |'):
            errors.append(f'第 {start_line + offset} 行是已解决问题；解决后应迁移到 RESOLVED_QUESTIONS，未决问题只保留 open')
    return errors


def scan_incidents(text: str) -> list[str]:
    errors: list[str] = []
    extracted = extract_section(text, "事故记录")
    if extracted is None:
        return errors
    start_line, content = extracted
    rows=[]
    for offset,line in enumerate(content.splitlines()):
        if not line.startswith('| 20'):
            continue
        parts=[p.strip() for p in line.strip('|').split('|')]
        if len(parts)>=4:
            rows.append((start_line+offset,parts[0],parts[-1]))
    dates=[r[1].split()[0] for r in rows]
    if dates != sorted(dates, reverse=True):
        errors.append('事故记录必须按时间倒序排列，最新事故在前')
    allowed={'open','mitigated','resolved'}
    for lineno,_date,status in rows:
        if status not in allowed:
            errors.append(f'第 {lineno} 行事故状态 `{status}` 非法；必须为 open/mitigated/resolved')
    return errors


def check_required_sections(text: str) -> list[str]:
    errors: list[str] = []
    for section in REQUIRED_SECTIONS:
        if extract_section(text, section) is None:
            errors.append(f"缺少 `## {section}` section；活状态模型要求状态使用规则、基线、外部索引、验证入口、未决问题和事故记录分层")
    return errors


def check_text(text: str, section_name: str = "人工控制基线", require_sections: bool = False) -> list[str]:
    errors = scan_snapshot(text, section_name)
    errors.extend(scan_legacy_structure(text))
    errors.extend(scan_open_questions(text))
    errors.extend(scan_incidents(text))
    if require_sections:
        errors.extend(check_required_sections(text))
    return errors


def main() -> int:
    configure_stdio_utf8()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", default="docs/PROJECT_STATUS.md", help="状态文件路径")
    parser.add_argument("--section", default="人工控制基线", help="人工控制基线 section 名（按二级标题子串匹配）")
    parser.add_argument(
        "--require-sections",
        action="store_true",
        help="额外要求文件具备活状态模型必备 section",
    )
    args = parser.parse_args()

    path = Path(args.file)
    if not path.exists():
        print(f"状态文件不存在：{path}", file=sys.stderr)
        return 2
    text = path.read_text(encoding="utf-8")

    errors = check_text(text, args.section, args.require_sections)

    if errors:
        print("PROJECT_STATUS 活状态语义检查失败：")
        for error in errors:
            print(f"- {error}")
        print("\n修复方向：PROJECT_STATUS 只保留状态索引、未决问题、事故记录和外部事实索引；")
        print("执行状态现场查 git/GitHub/tracking issue，例行验证证据放 commit message、PR body 和 CI Checks。")
        return 1
    print("PROJECT_STATUS 活状态语义检查通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
