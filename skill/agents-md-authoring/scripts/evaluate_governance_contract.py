#!/usr/bin/env python3
"""governance contract 参考求值器。

只实现 consumer 协议原语：canonical hash、MAJOR 版本兼容、applies_when 三态求值、
逐项枚举与 fail-closed。它不扫描目标仓库、不判断证据质量、不生成目标项目治理文档。

用法：
    python evaluate_governance_contract.py --supported-major 1 --facts facts.json
    python evaluate_governance_contract.py --contract governance-contract.json --supported-major 1 --strict
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

TRI_TRUE = "true"
TRI_FALSE = "false"
TRI_UNKNOWN = "unknown"
TRI_VALUES = {TRI_TRUE, TRI_FALSE, TRI_UNKNOWN}

SEMVER_RE = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)"
    r"(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
    r"(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$"
)


class EvaluationError(Exception):
    """输入或 contract 无法按协议求值。"""


def configure_stdio_utf8() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            reconfigure(encoding="utf-8", errors="replace")
        except (OSError, ValueError):
            pass


def canonical_sha256_bytes(data: bytes) -> str:
    """contract canonical hash：原始字节 SHA-256，小写十六进制。"""
    return hashlib.sha256(data).hexdigest()


def canonical_sha256_file(path: Path) -> str:
    return canonical_sha256_bytes(path.read_bytes())


def parse_semver_major(version: object) -> int:
    if not isinstance(version, str):
        raise EvaluationError(f"contract_version 缺失或不是字符串：{version!r}")
    match = SEMVER_RE.fullmatch(version)
    if not match:
        raise EvaluationError(f"contract_version 不是合法 SemVer：{version!r}")
    return int(match.group(1))


def load_json_file(path: Path, label: str) -> tuple[Any, bytes]:
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise EvaluationError(f"{label} 无法读取：{path}：{exc}") from exc
    try:
        return json.loads(raw.decode("utf-8")), raw
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise EvaluationError(f"{label} 不是有效 UTF-8 JSON：{path}：{exc}") from exc


def normalize_fact_value(name: str, value: object) -> str:
    if isinstance(value, bool):
        return TRI_TRUE if value else TRI_FALSE
    if isinstance(value, str) and value == TRI_UNKNOWN:
        return value
    raise EvaluationError(f"facts 中 predicate `{name}` 的值必须是 true/false 布尔或 'unknown'，实际为 {value!r}")


def load_facts(obj: object, predicates: dict[str, Any]) -> dict[str, str]:
    if obj is None:
        return {}
    if not isinstance(obj, dict):
        raise EvaluationError("facts JSON 顶层必须是对象：{predicate 名: true/false/'unknown'}")
    unknown_keys = sorted(key for key in obj if key not in predicates)
    if unknown_keys:
        raise EvaluationError(f"facts 包含 contract 未注册 predicate：{', '.join(unknown_keys)}")
    return {str(key): normalize_fact_value(str(key), value) for key, value in obj.items()}


def eval_applies_when(node: object, predicates: dict[str, Any], facts: dict[str, str]) -> str:
    if isinstance(node, str):
        if node not in predicates:
            raise EvaluationError(f"applies_when 引用未注册谓词 `{node}`；必须 fail closed")
        return facts.get(node, TRI_UNKNOWN)
    if not isinstance(node, dict) or len(node) != 1:
        raise EvaluationError("applies_when 节点必须是字符串谓词，或只含一个键的 any/all/not 对象")
    op, operand = next(iter(node.items()))
    if op in ("any", "all"):
        if not isinstance(operand, list) or not operand:
            raise EvaluationError(f"applies_when.{op} 必须是非空数组")
        values = [eval_applies_when(child, predicates, facts) for child in operand]
        if op == "any":
            if TRI_TRUE in values:
                return TRI_TRUE
            if TRI_UNKNOWN in values:
                return TRI_UNKNOWN
            return TRI_FALSE
        if TRI_FALSE in values:
            return TRI_FALSE
        if TRI_UNKNOWN in values:
            return TRI_UNKNOWN
        return TRI_TRUE
    if op == "not":
        value = eval_applies_when(operand, predicates, facts)
        if value == TRI_UNKNOWN:
            return TRI_UNKNOWN
        return TRI_FALSE if value == TRI_TRUE else TRI_TRUE
    raise EvaluationError(f"applies_when 不支持的操作 `{op}`；只允许 any/all/not")


def collect_expression_predicates(node: object, output: set[str] | None = None) -> set[str]:
    if output is None:
        output = set()
    if isinstance(node, str):
        output.add(node)
        return output
    if isinstance(node, dict) and len(node) == 1:
        op, operand = next(iter(node.items()))
        if op in ("any", "all") and isinstance(operand, list):
            for child in operand:
                collect_expression_predicates(child, output)
        elif op == "not":
            collect_expression_predicates(operand, output)
    return output


def evaluate_contract(contract: object, contract_raw: bytes, facts_obj: object, supported_major: int) -> dict[str, Any]:
    if not isinstance(contract, dict):
        raise EvaluationError("contract 顶层必须是 JSON object")
    version = contract.get("contract_version")
    major = parse_semver_major(version)
    if major != supported_major:
        raise EvaluationError(
            f"unsupported MAJOR：contract major={major}，consumer supported major={supported_major}；必须 fail closed"
        )

    predicates = contract.get("predicates")
    if not isinstance(predicates, dict):
        raise EvaluationError("contract predicates 缺失或不是 object")
    items = contract.get("items")
    if not isinstance(items, list):
        raise EvaluationError("contract items 缺失或不是 array")

    facts = load_facts(facts_obj, predicates)
    fact_output = {
        name: {
            "value": facts.get(name, TRI_UNKNOWN),
            "source": "provided" if name in facts else "missing",
        }
        for name in sorted(predicates)
    }

    evaluated_items: list[dict[str, Any]] = []
    unknown_item_ids: list[str] = []
    seen_item_ids: set[str] = set()
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            raise EvaluationError(f"contract items[{index}] 不是 object")
        item_id = item.get("id")
        if not isinstance(item_id, str) or not item_id:
            raise EvaluationError(f"contract items[{index}] 缺少稳定字符串 id")
        if item_id in seen_item_ids:
            raise EvaluationError(f"contract items 含重复稳定 id `{item_id}`；必须 fail closed")
        seen_item_ids.add(item_id)
        applies = item.get("applies_when")
        if applies is None:
            applicability = "applicable"
            unknown_predicates: list[str] = []
        else:
            result = eval_applies_when(applies, predicates, facts)
            applicability = {
                TRI_TRUE: "applicable",
                TRI_FALSE: "not_applicable",
                TRI_UNKNOWN: "unknown",
            }[result]
            names = collect_expression_predicates(applies)
            unknown_predicates = sorted(name for name in names if facts.get(name, TRI_UNKNOWN) == TRI_UNKNOWN)
        if applicability == "unknown":
            unknown_item_ids.append(item_id)
        evaluated_items.append(
            {
                "id": item_id,
                "title": item.get("title"),
                "requirement": item.get("requirement"),
                "applicability": applicability,
                "unknown_predicates": unknown_predicates,
            }
        )

    blocking_reasons: list[str] = []
    if unknown_item_ids:
        blocking_reasons.append(
            "存在适用性为 unknown 的治理项；unknown 不得当成 false，治理生成不得声称完成：" + ", ".join(unknown_item_ids)
        )

    return {
        "contract": {
            "skill": contract.get("skill"),
            "contract_version": version,
            "sha256": canonical_sha256_bytes(contract_raw),
            "supported_major": supported_major,
            "compatibility": "compatible",
        },
        "predicates": fact_output,
        "items": evaluated_items,
        "evaluation": {
            "status": "blocked" if unknown_item_ids else "complete",
            "unknown_item_ids": unknown_item_ids,
            "blocking_reasons": blocking_reasons,
        },
    }


def main() -> int:
    configure_stdio_utf8()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--contract", default=None, help="contract JSON 路径；默认 <skill-root>/governance-contract.json")
    parser.add_argument("--facts", default=None, help="predicate facts JSON；缺省时所有 predicate 为 unknown")
    parser.add_argument("--supported-major", type=int, required=True, help="consumer 显式支持的 contract MAJOR 版本")
    parser.add_argument("--strict", action="store_true", help="evaluation.status 为 blocked 时以 1 退出")
    parser.add_argument("--pretty", action="store_true", help="缩进输出 JSON")
    args = parser.parse_args()

    script_dir = Path(__file__).resolve().parent
    default_contract = script_dir.parent / "governance-contract.json"
    contract_path = Path(args.contract).resolve() if args.contract else default_contract

    try:
        contract, contract_raw = load_json_file(contract_path, "contract")
        facts_obj = None
        if args.facts:
            facts_obj, _ = load_json_file(Path(args.facts).resolve(), "facts")
        result = evaluate_contract(contract, contract_raw, facts_obj, args.supported_major)
    except EvaluationError as exc:
        print(f"governance contract 求值失败：{exc}", file=sys.stderr)
        return 1

    json.dump(result, sys.stdout, ensure_ascii=False, indent=2 if args.pretty else None, sort_keys=True)
    sys.stdout.write("\n")
    if args.strict and result["evaluation"]["status"] != "complete":
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
