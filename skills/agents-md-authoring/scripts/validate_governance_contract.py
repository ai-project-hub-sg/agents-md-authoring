#!/usr/bin/env python3
"""校验 governance-contract.json 结构、谓词注册、资产存在性与 required-files.md 双向不失步。

契约语义见 references/governance-contract.md。本脚本只依赖标准库。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from _console_output import configure_stdio_utf8

SEMVER_RE = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)"
    r"(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
    r"(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$"
)

VALID_LEVELS = {"core", "conditional", "recommended"}
VALID_EVIDENCE_TYPES = {"target_path", "decision", "external_query", "human_review"}
VALID_PREDICATE_TYPES = {"boolean"}
VALID_UNKNOWN_POLICIES = {"blocks_completion"}

# 反向防漂移提取：只有这些目录前缀的 token 才视为仓库文件路径。
PATH_DIR_PREFIXES = ("docs/", "scripts/", "references/", "assets/", "design/")
# 无斜杠的根文件：以常见扩展名结尾，或属于已知无扩展名根文件。
ROOT_FILE_EXTENSIONS = (".md", ".py", ".json", ".yaml", ".yml", ".toml", ".cfg", ".txt")
ROOT_FILE_NAMES = {"LICENSE", "COPYING", "VERSION", "CHANGELOG", "README", ".gitignore", ".gitattributes"}

BACKTICK_RE = re.compile(r"`([^`]+)`")


def extract_path_tokens(markdown_text: str) -> list[str]:
    """从 Markdown 反引号中提取疑似仓库文件路径的 token（与契约做反向防漂移）。"""
    tokens: set[str] = set()
    for raw in BACKTICK_RE.findall(markdown_text):
        token = raw.strip()
        if not token or any(ch.isspace() for ch in token):
            continue
        if token.startswith(PATH_DIR_PREFIXES):
            tokens.add(token)
        elif "/" not in token and (token.endswith(ROOT_FILE_EXTENSIONS) or token in ROOT_FILE_NAMES):
            tokens.add(token)
    return sorted(tokens)


def iter_target_paths(item: dict) -> list[str]:
    """展开 item required_evidence 中所有 target_path 字面量（value 与 any_of）。"""
    paths: list[str] = []
    for evidence in item.get("required_evidence", []):
        if evidence.get("type") != "target_path":
            continue
        if "value" in evidence:
            paths.append(evidence["value"])
        for alt in evidence.get("any_of", []):
            paths.append(alt)
    return paths


def check_applies_when(node: object, predicates: dict, item_id: str, errors: list[str]) -> None:
    """递归校验 applies_when 结构：只含 any/all/not，叶子必须是已注册谓词。"""
    if isinstance(node, str):
        if node not in predicates:
            errors.append(f"item {item_id}: applies_when 引用未注册谓词 `{node}`")
        return
    if not isinstance(node, dict):
        errors.append(f"item {item_id}: applies_when 节点必须是字符串谓词或 any/all/not 对象")
        return
    if len(node) != 1:
        errors.append(f"item {item_id}: applies_when 组合节点必须且只能有一个键（any/all/not）")
        return
    op, operand = next(iter(node.items()))
    if op in ("any", "all"):
        if not isinstance(operand, list) or not operand:
            errors.append(f"item {item_id}: applies_when.{op} 必须是非空数组")
            return
        for child in operand:
            check_applies_when(child, predicates, item_id, errors)
    elif op == "not":
        check_applies_when(operand, predicates, item_id, errors)
    else:
        errors.append(f"item {item_id}: applies_when 不支持的操作 `{op}`（只允许 any/all/not）")


def validate_contract(contract: dict, skill_root: Path, required_files_text: str) -> list[str]:
    errors: list[str] = []

    version = contract.get("contract_version")
    if not isinstance(version, str) or not SEMVER_RE.fullmatch(version):
        errors.append(f"contract_version 缺失或不是合法 SemVer：{version!r}")

    predicates = contract.get("predicates")
    if not isinstance(predicates, dict) or not predicates:
        errors.append("predicates 缺失或为空")
        predicates = {}
    for name, pred in predicates.items():
        if pred.get("type") not in VALID_PREDICATE_TYPES:
            errors.append(f"predicate {name}: type 必须是 boolean")
        if pred.get("unknown") not in VALID_UNKNOWN_POLICIES:
            errors.append(f"predicate {name}: unknown 必须是 blocks_completion")
        if not pred.get("question"):
            errors.append(f"predicate {name}: 缺少向用户提问的 question 文本")

    items = contract.get("items")
    if not isinstance(items, list) or not items:
        errors.append("items 缺失或为空")
        items = []

    seen_ids: set[str] = set()
    all_asset_paths: list[str] = []
    for item in items:
        item_id = item.get("id", "<missing id>")
        if item_id in seen_ids:
            errors.append(f"item id 重复：{item_id}")
        seen_ids.add(item_id)

        level = item.get("requirement")
        if level not in VALID_LEVELS:
            errors.append(f"item {item_id}: requirement 必须是 core/conditional/recommended，实际为 {level!r}")
        applies = item.get("applies_when")
        if level == "core" and applies is not None:
            errors.append(f"item {item_id}: core 级别不得有 applies_when")
        if level == "conditional" and applies is None:
            errors.append(f"item {item_id}: conditional 级别必须显式给出 applies_when")
        if applies is not None:
            check_applies_when(applies, predicates, item_id, errors)

        section = item.get("docs_section")
        if not section:
            errors.append(f"item {item_id}: 缺少 docs_section（required-files.md 中的人类解释锚点）")
        elif section not in required_files_text:
            errors.append(f"item {item_id}: docs_section `{section}` 未在 required-files.md 中出现")

        evidence = item.get("required_evidence")
        if not isinstance(evidence, list):
            errors.append(f"item {item_id}: required_evidence 必须是数组")
            evidence = []
        for entry in evidence:
            etype = entry.get("type")
            if etype not in VALID_EVIDENCE_TYPES:
                errors.append(f"item {item_id}: 未知证据类型 {etype!r}")
                continue
            if etype == "target_path":
                has_value = bool(entry.get("value"))
                any_of = entry.get("any_of")
                if has_value == bool(any_of):
                    errors.append(f"item {item_id}: target_path 证据必须且只能使用 value 或 any_of 之一")
                if any_of is not None and (not isinstance(any_of, list) or len(any_of) < 2):
                    errors.append(f"item {item_id}: target_path any_of 至少包含两个候选路径")
            elif not entry.get("value"):
                errors.append(f"item {item_id}: {etype} 证据缺少 value 描述")

        assets = item.get("provided_assets", {})
        for key in ("references", "templates", "scripts"):
            for asset in assets.get(key, []):
                all_asset_paths.append(asset)
                if not (skill_root / asset).exists():
                    errors.append(f"item {item_id}: provided_assets 引用的文件不存在：{asset}")

    return errors


def check_drift(contract: dict, contract_raw: str, required_files_text: str) -> list[str]:
    """双向防漂移：contract target_path 必须出现在 required-files.md；required-files 中的路径 token 必须被 contract 覆盖。"""
    errors: list[str] = []

    for item in contract.get("items", []):
        item_id = item.get("id", "<missing id>")
        for path in iter_target_paths(item):
            if path not in required_files_text:
                errors.append(
                    f"正向漂移：item {item_id} 的 target_path `{path}` 未在 required-files.md 中出现；"
                    "契约不得发明人类文档未定义的政策"
                )

    covered_text = contract_raw
    for token in extract_path_tokens(required_files_text):
        if token not in covered_text:
            errors.append(
                f"反向漂移：required-files.md 中的路径 `{token}` 未被 contract 任何 item 的证据或资产覆盖；"
                "要么补入 contract，要么修正 required-files.md"
            )
    return errors


def main() -> int:
    configure_stdio_utf8()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skill-root", default=None, help="skill 根目录（含 governance-contract.json）；默认按脚本位置推导")
    parser.add_argument("--contract", default=None, help="contract JSON 路径；默认 <skill-root>/governance-contract.json")
    parser.add_argument("--required-files", default=None, help="required-files.md 路径；默认 <skill-root>/references/required-files.md")
    args = parser.parse_args()

    if args.skill_root:
        skill_root = Path(args.skill_root).resolve()
    else:
        skill_root = Path(__file__).resolve().parents[1]
    contract_path = Path(args.contract).resolve() if args.contract else skill_root / "governance-contract.json"
    required_files_path = (
        Path(args.required_files).resolve() if args.required_files else skill_root / "references" / "required-files.md"
    )

    if not contract_path.exists():
        print(f"contract 不存在：{contract_path}", file=sys.stderr)
        return 2
    if not required_files_path.exists():
        print(f"required-files.md 不存在：{required_files_path}", file=sys.stderr)
        return 2

    contract_raw = contract_path.read_text(encoding="utf-8")
    try:
        contract = json.loads(contract_raw)
    except json.JSONDecodeError as exc:
        print(f"contract JSON 无法解析：{exc}", file=sys.stderr)
        return 1

    required_files_text = required_files_path.read_text(encoding="utf-8")

    errors = validate_contract(contract, skill_root, required_files_text)
    errors.extend(check_drift(contract, contract_raw, required_files_text))

    if errors:
        print("governance contract 校验失败：")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"governance contract 校验通过：{contract.get('contract_version')}（{len(contract.get('items', []))} 个治理项）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
