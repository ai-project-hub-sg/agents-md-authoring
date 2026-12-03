#!/usr/bin/env python3
"""校验 governance coverage artifact 是否按 contract 逐项、可审计地表达覆盖结果。

本脚本实现协议关键一致性检查，不试图成为完整 JSON Schema 实现；schema 文件供
consumer 使用任意语言/工具校验基础结构。本脚本只依赖标准库。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

import evaluate_governance_contract as evaluator

ARTIFACT_TYPE = "agents-md-authoring.governance-coverage"
SCHEMA_MAJOR = 1
SEMVER_RE = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)"
    r"(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
    r"(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$"
)
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")

COMPANION_STATUSES = {"available", "unavailable", "ambiguous", "incompatible"}
PREDICATE_SOURCES = {"repo_evidence", "user_answer", "host_fact", "not_determined"}
TRI_VALUES = {"true", "false", "unknown"}
APPLICABILITIES = {"applicable", "not_applicable", "unknown"}
ITEM_STATUSES = {"covered", "missing", "waived", "not_applicable", "unknown"}
EVIDENCE_TYPES = {"target_path", "decision", "external_query", "human_review", "other"}
COMPLETION_STATUSES = {"complete", "blocked", "incomplete"}

TOP_LEVEL_KEYS = {
    "artifact_type",
    "schema_version",
    "generated_at",
    "companion",
    "predicates",
    "items",
    "completion",
    "project_specific_extensions",
}
COMPANION_KEYS = {"name", "status", "contract_version", "contract_sha256"}
PREDICATE_KEYS = {"value", "source", "evidence", "reason"}
ITEM_KEYS = {
    "id",
    "applicability",
    "status",
    "evidence",
    "not_applicable_reason",
    "unknown_reason",
    "waiver",
    "notes",
}
WAIVER_KEYS = {"approved_by", "evidence", "revisit_when"}
EVIDENCE_KEYS = {"type", "value", "note"}
COMPLETION_KEYS = {"status", "blocking_reasons"}
EXTENSION_KEYS = {"id", "status", "evidence", "notes"}


def configure_stdio_utf8() -> None:
    evaluator.configure_stdio_utf8()


def load_json(path: Path, label: str) -> tuple[Any, bytes]:
    try:
        return evaluator.load_json_file(path, label)
    except evaluator.EvaluationError:
        raise


def unknown_keys(obj: dict[str, Any], allowed: set[str], label: str, errors: list[str]) -> None:
    extra = sorted(str(key) for key in obj if key not in allowed)
    if extra:
        errors.append(f"{label} 含未定义字段：{', '.join(extra)}")


def nonempty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate_evidence(entries: object, label: str, errors: list[str]) -> int:
    if entries is None:
        return 0
    if not isinstance(entries, list):
        errors.append(f"{label}.evidence 必须是数组")
        return 0
    count = 0
    for index, entry in enumerate(entries):
        entry_label = f"{label}.evidence[{index}]"
        if not isinstance(entry, dict):
            errors.append(f"{entry_label} 必须是 object")
            continue
        unknown_keys(entry, EVIDENCE_KEYS, entry_label, errors)
        if entry.get("type") not in EVIDENCE_TYPES:
            errors.append(f"{entry_label}.type 必须是 {sorted(EVIDENCE_TYPES)} 之一")
        if not nonempty(entry.get("value")):
            errors.append(f"{entry_label}.value 必须是非空字符串")
        count += 1
    return count


def validate_waiver(waiver: object, label: str, errors: list[str]) -> bool:
    if not isinstance(waiver, dict):
        errors.append(f"{label}.waiver 必须是 object")
        return False
    unknown_keys(waiver, WAIVER_KEYS, f"{label}.waiver", errors)
    ok = True
    if not nonempty(waiver.get("approved_by")):
        errors.append(f"{label}.waiver.approved_by 必须是非空字符串")
        ok = False
    if not nonempty(waiver.get("evidence")):
        errors.append(f"{label}.waiver.evidence 必须是非空批准证据")
        ok = False
    return ok


def validate_predicates(
    coverage: dict[str, Any],
    contract: dict[str, Any],
    companion_available: bool,
    errors: list[str],
) -> dict[str, str]:
    predicates_obj = coverage.get("predicates")
    contract_predicates = contract.get("predicates") if isinstance(contract.get("predicates"), dict) else {}
    if not isinstance(predicates_obj, dict):
        errors.append("predicates 必须是 object")
        return {}

    values: dict[str, str] = {}
    for name, entry in predicates_obj.items():
        label = f"predicates.{name}"
        if not isinstance(entry, dict):
            errors.append(f"{label} 必须是 object")
            continue
        unknown_keys(entry, PREDICATE_KEYS, label, errors)
        value = entry.get("value")
        source = entry.get("source")
        if value not in TRI_VALUES:
            errors.append(f"{label}.value 必须是 true/false/unknown 之一")
        else:
            values[str(name)] = value
        if source not in PREDICATE_SOURCES:
            errors.append(f"{label}.source 必须是 {sorted(PREDICATE_SOURCES)} 之一")
        if value in ("true", "false"):
            if source == "not_determined":
                errors.append(f"{label} 已确定为 {value}，source 不得是 not_determined")
            if not nonempty(entry.get("evidence")):
                errors.append(f"{label} 已确定为 {value}，必须提供 evidence")
        if value == "unknown" and not nonempty(entry.get("reason")):
            errors.append(f"{label} 为 unknown，必须提供 reason")

    if companion_available:
        expected = set(contract_predicates)
        actual = set(str(key) for key in predicates_obj)
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        if missing:
            errors.append("predicates 缺少 contract 注册谓词：" + ", ".join(missing))
        if extra:
            errors.append("predicates 包含 contract 未注册谓词：" + ", ".join(extra))
    return values


def expected_applicability(item: dict[str, Any], predicates: dict[str, Any], facts: dict[str, str]) -> str:
    applies = item.get("applies_when")
    if applies is None:
        return "applicable"
    result = evaluator.eval_applies_when(applies, predicates, facts)
    return {
        evaluator.TRI_TRUE: "applicable",
        evaluator.TRI_FALSE: "not_applicable",
        evaluator.TRI_UNKNOWN: "unknown",
    }[result]


def validate_items(
    coverage: dict[str, Any],
    contract: dict[str, Any],
    predicate_values: dict[str, str],
    companion_available: bool,
    errors: list[str],
) -> tuple[list[dict[str, Any]], bool, bool]:
    rows_obj = coverage.get("items")
    if not isinstance(rows_obj, list):
        errors.append("items 必须是数组")
        return [], False, False

    contract_items = contract.get("items") if isinstance(contract.get("items"), list) else []
    contract_by_id = {item.get("id"): item for item in contract_items if isinstance(item, dict) and isinstance(item.get("id"), str)}
    contract_ids = set(contract_by_id)
    contract_predicates = contract.get("predicates") if isinstance(contract.get("predicates"), dict) else {}

    rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    duplicates: set[str] = set()
    has_unknown = False
    has_missing = False

    for index, row in enumerate(rows_obj):
        label = f"items[{index}]"
        if not isinstance(row, dict):
            errors.append(f"{label} 必须是 object")
            continue
        rows.append(row)
        unknown_keys(row, ITEM_KEYS, label, errors)
        item_id = row.get("id")
        if not nonempty(item_id):
            errors.append(f"{label}.id 必须是非空字符串")
            item_id = f"<invalid-{index}>"
        elif item_id in seen:
            duplicates.add(item_id)
        else:
            seen.add(item_id)

        applicability = row.get("applicability")
        status = row.get("status")
        if applicability not in APPLICABILITIES:
            errors.append(f"{label}.applicability 必须是 {sorted(APPLICABILITIES)} 之一")
        if status not in ITEM_STATUSES:
            errors.append(f"{label}.status 必须是 {sorted(ITEM_STATUSES)} 之一")

        evidence_count = validate_evidence(row.get("evidence"), label, errors)
        if status == "covered" and evidence_count == 0:
            errors.append(f"{label} 标记 covered 但 evidence 为空")
        if status == "waived":
            if applicability != "applicable":
                errors.append(f"{label} 只有 applicable 的治理项才能标记 waived")
            if "waiver" not in row:
                errors.append(f"{label} 标记 waived 但缺少 waiver")
            else:
                validate_waiver(row.get("waiver"), label, errors)
        elif "waiver" in row:
            errors.append(f"{label} 未标记 waived 不得携带 waiver")

        if applicability == "not_applicable":
            if status != "not_applicable":
                errors.append(f"{label} applicability 为 not_applicable 时 status 必须也是 not_applicable")
            if not nonempty(row.get("not_applicable_reason")):
                errors.append(f"{label} 为 not_applicable，必须提供 not_applicable_reason")
        elif status == "not_applicable":
            errors.append(f"{label} applicability 不是 not_applicable，status 不得标记 not_applicable")

        if applicability == "unknown" or status == "unknown":
            has_unknown = True
            if not nonempty(row.get("unknown_reason")):
                errors.append(f"{label} 含 unknown，必须提供 unknown_reason")
        if status == "missing" and applicability == "applicable":
            has_missing = True

        if companion_available and isinstance(item_id, str) and item_id in contract_by_id:
            try:
                expected = expected_applicability(contract_by_id[item_id], contract_predicates, predicate_values)
            except evaluator.EvaluationError as exc:
                errors.append(f"{label} 无法按 contract 求值 expected applicability：{exc}")
                continue
            if applicability in APPLICABILITIES and applicability != expected:
                errors.append(f"{label} applicability={applicability} 与 predicate 求值结果 {expected} 不一致")

    if duplicates:
        errors.append("items 含重复 contract item id：" + ", ".join(sorted(duplicates)))
    if companion_available:
        actual_ids = {row.get("id") for row in rows if isinstance(row.get("id"), str)}
        missing_ids = sorted(contract_ids - actual_ids)
        extra_ids = sorted(actual_ids - contract_ids)
        if missing_ids:
            errors.append("items 缺少 contract 治理项：" + ", ".join(missing_ids))
        if extra_ids:
            errors.append("items 含 contract 未定义 id；project-specific 内容必须放入 project_specific_extensions：" + ", ".join(extra_ids))
        if len(rows) != len(contract_ids):
            has_missing = True
    return rows, has_unknown, has_missing


def validate_completion(
    coverage: dict[str, Any],
    companion_status: str,
    has_unknown: bool,
    has_missing: bool,
    errors: list[str],
) -> None:
    completion = coverage.get("completion")
    if not isinstance(completion, dict):
        errors.append("completion 必须是 object")
        return
    unknown_keys(completion, COMPLETION_KEYS, "completion", errors)
    status = completion.get("status")
    if status not in COMPLETION_STATUSES:
        errors.append(f"completion.status 必须是 {sorted(COMPLETION_STATUSES)} 之一")
        return
    reasons = completion.get("blocking_reasons")
    if not isinstance(reasons, list) or any(not isinstance(reason, str) for reason in reasons):
        errors.append("completion.blocking_reasons 必须是字符串数组")
    if companion_status != "available" and status != "blocked":
        errors.append("companion 非 available 时 completion.status 必须是 blocked")
    if status == "complete":
        if companion_status != "available":
            errors.append("companion 非 available 时不得声称 complete")
        if has_unknown:
            errors.append("存在 unknown 时不得声称 complete")
        if has_missing:
            errors.append("存在未覆盖/缺失 contract item 时不得声称 complete")
    if has_unknown and status != "blocked":
        errors.append("存在 unknown 时 completion.status 必须是 blocked")
    if companion_status == "available" and has_missing and not has_unknown and status != "incomplete":
        errors.append("存在未覆盖/缺失 contract item 且无 unknown 时 completion.status 必须是 incomplete")


def validate_extensions(coverage: dict[str, Any], contract: dict[str, Any], errors: list[str]) -> None:
    extensions = coverage.get("project_specific_extensions")
    if not isinstance(extensions, list):
        errors.append("project_specific_extensions 必须是数组")
        return
    contract_ids = {
        item.get("id")
        for item in contract.get("items", [])
        if isinstance(item, dict) and isinstance(item.get("id"), str)
    }
    for index, extension in enumerate(extensions):
        label = f"project_specific_extensions[{index}]"
        if not isinstance(extension, dict):
            errors.append(f"{label} 必须是 object")
            continue
        unknown_keys(extension, EXTENSION_KEYS, label, errors)
        ext_id = extension.get("id")
        if not nonempty(ext_id):
            errors.append(f"{label}.id 必须是非空字符串")
        elif ext_id in contract_ids:
            errors.append(f"{label}.id 与 contract item id 冲突：{ext_id}")
        if extension.get("status") not in ITEM_STATUSES:
            errors.append(f"{label}.status 必须是 {sorted(ITEM_STATUSES)} 之一")
        validate_evidence(extension.get("evidence"), label, errors)


def validate_coverage(coverage: object, contract: dict[str, Any], contract_raw: bytes) -> list[str]:
    errors: list[str] = []
    if not isinstance(coverage, dict):
        return ["coverage artifact 顶层必须是 JSON object"]
    unknown_keys(coverage, TOP_LEVEL_KEYS, "coverage artifact", errors)

    if coverage.get("artifact_type") != ARTIFACT_TYPE:
        errors.append(f"artifact_type 必须是 {ARTIFACT_TYPE!r}")
    schema_version = coverage.get("schema_version")
    if not isinstance(schema_version, str) or not SEMVER_RE.fullmatch(schema_version):
        errors.append(f"schema_version 缺失或不是合法 SemVer：{schema_version!r}")
    else:
        major = int(schema_version.split(".", 1)[0])
        if major != SCHEMA_MAJOR:
            errors.append(f"unsupported coverage schema MAJOR：{major}；本 validator 支持 {SCHEMA_MAJOR}")

    companion = coverage.get("companion")
    companion_status = "unavailable"
    if not isinstance(companion, dict):
        errors.append("companion 必须是 object")
    else:
        unknown_keys(companion, COMPANION_KEYS, "companion", errors)
        if companion.get("name") != "agents-md-authoring":
            errors.append("companion.name 必须是 agents-md-authoring")
        status = companion.get("status")
        if status not in COMPANION_STATUSES:
            errors.append(f"companion.status 必须是 {sorted(COMPANION_STATUSES)} 之一")
        else:
            companion_status = status
        version = companion.get("contract_version")
        sha256 = companion.get("contract_sha256")
        if companion_status == "available":
            if not isinstance(version, str) or not SEMVER_RE.fullmatch(version):
                errors.append("companion available 时 contract_version 必须是合法 SemVer")
            elif version != contract.get("contract_version"):
                errors.append(
                    f"companion.contract_version={version} 与 contract 文件版本 {contract.get('contract_version')} 不一致"
                )
            if not isinstance(sha256, str) or not SHA256_RE.fullmatch(sha256):
                errors.append("companion available 时 contract_sha256 必须是小写 64 位十六进制")
            else:
                actual = evaluator.canonical_sha256_bytes(contract_raw)
                if sha256 != actual:
                    errors.append(f"companion.contract_sha256 与 contract 原始字节 hash 不一致：expected {sha256}, actual {actual}")
        else:
            if version is not None and (not isinstance(version, str) or not SEMVER_RE.fullmatch(version)):
                errors.append("companion.contract_version 如提供必须是合法 SemVer")
            if sha256 is not None and (not isinstance(sha256, str) or not SHA256_RE.fullmatch(sha256)):
                errors.append("companion.contract_sha256 如提供必须是小写 64 位十六进制")

    companion_available = companion_status == "available"
    predicate_values = validate_predicates(coverage, contract, companion_available, errors)
    _, has_unknown, has_missing = validate_items(coverage, contract, predicate_values, companion_available, errors)
    validate_completion(coverage, companion_status, has_unknown, has_missing, errors)
    validate_extensions(coverage, contract, errors)
    return errors


def main() -> int:
    configure_stdio_utf8()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("coverage", help="coverage artifact JSON 路径")
    parser.add_argument("--contract", default=None, help="contract JSON 路径；默认 <skill-root>/governance-contract.json")
    args = parser.parse_args()

    script_dir = Path(__file__).resolve().parent
    contract_path = Path(args.contract).resolve() if args.contract else script_dir.parent / "governance-contract.json"
    coverage_path = Path(args.coverage).resolve()

    try:
        contract, contract_raw = load_json(contract_path, "contract")
        coverage, _ = load_json(coverage_path, "coverage artifact")
    except evaluator.EvaluationError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    if not isinstance(contract, dict):
        print("contract 顶层必须是 JSON object", file=sys.stderr)
        return 2

    errors = validate_coverage(coverage, contract, contract_raw)
    if errors:
        print("governance coverage 校验失败：")
        for error in errors:
            print(f"- {error}")
        return 1
    print("governance coverage 校验通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
