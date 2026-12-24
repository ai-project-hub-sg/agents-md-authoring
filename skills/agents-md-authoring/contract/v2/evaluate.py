#!/usr/bin/env python3
"""governance contract v2 参考求值器（零依赖，协议一致性工具）。

只实现协议原语：canonical hash、MAJOR 版本兼容、applies_when 三态求值、
capability mapping 优先级解析、分维度 completion 三态计算。
它不扫描目标仓库、不判断证据质量、不生成目标项目治理文档——业务证据真实性归
consumer、项目检查工具与人工审核（spec 第 8.2 节）。

用法：
    python evaluate.py --core core.json --input eval-input.json --supported-major 2
    python evaluate.py --core core.json --input in.json --supported-major 2 --profile profile.json --strict

input JSON 形态：
    {
      "predicates": {"uses_git": true, "git-identity-governance:multi_contributor": "unknown"},
      "mappings":   {"decision_log": {"value": "docs/DECISIONS.md", "source": "project_custom"}},
      "obligation_rows": [
        {"id": "core.change-control", "scope": "core", "status": "covered",
         "waiver": {"approved_by": "...", "evidence": "...", "revisit_when": "..."}}
      ],
      "enabled_profiles": ["git-identity-governance"]
    }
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

VALID_REQUIREMENT_TYPES = {"capability_mapping", "decision", "external_query", "human_review"}
VALID_OBLIGATION_STATUS = {"covered", "missing", "waived", "not_applicable", "unknown"}
VALID_MAPPING_SOURCES = {"core_default", "profile_default", "project_custom"}

SEMVER_RE = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)"
    r"(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
    r"(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$"
)


class EvaluationError(Exception):
    """输入或 artifact 无法按协议求值；对应 fail-closed 方向。"""


def configure_stdio_utf8() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def canonical_sha256_bytes(data: bytes) -> str:
    """canonical hash：原始字节 SHA-256，小写十六进制（换行/空白/键序皆属 identity）。"""
    return hashlib.sha256(data).hexdigest()


def canonical_sha256_file(path: Path) -> str:
    return canonical_sha256_bytes(path.read_bytes())


def parse_semver_major(version: object) -> int:
    if not isinstance(version, str):
        raise EvaluationError(f"version 缺失或不是字符串：{version!r}")
    match = SEMVER_RE.fullmatch(version)
    if not match:
        raise EvaluationError(f"version 不是合法 SemVer：{version!r}")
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


# ---------- applies_when 三态求值（语义继承 v1 不变） ----------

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


def normalize_fact_value(name: str, value: object) -> str:
    if isinstance(value, bool):
        return TRI_TRUE if value else TRI_FALSE
    if isinstance(value, str) and value == TRI_UNKNOWN:
        return value
    raise EvaluationError(f"predicates 输入中 `{name}` 的值必须是 true/false 布尔或 'unknown'，实际为 {value!r}")


# ---------- capability mapping 优先级解析 ----------

def resolve_mappings(
    capabilities: dict[str, Any],
    profile_defaults: dict[str, str],
    project_mappings: dict[str, Any],
) -> dict[str, Any]:
    """project_custom > profile_default > core_default。返回每个 capability 的有效 mapping 与来源。"""
    resolved: dict[str, Any] = {}
    for name, cap in sorted(capabilities.items()):
        if name in project_mappings:
            entry = project_mappings[name]
            if not isinstance(entry, dict) or "value" not in entry:
                raise EvaluationError(f"mappings[{name}] 必须含 value")
            resolved[name] = {
                "value": entry["value"],
                "source": "project_custom",
                "effective": True,
            }
        elif name in profile_defaults:
            resolved[name] = {"value": profile_defaults[name], "source": "profile_default", "effective": True}
        elif cap.get("default") is not None:
            resolved[name] = {"value": cap["default"], "source": "core_default", "effective": True}
        else:
            resolved[name] = {"value": None, "source": None, "effective": False}
    return resolved


# ---------- completion 三态计算（spec 第 8.1 节定义） ----------

def waiver_is_valid(waiver: object) -> bool:
    return (
        isinstance(waiver, dict)
        and bool(waiver.get("approved_by"))
        and bool(waiver.get("evidence"))
        and bool(waiver.get("revisit_when"))
    )


def compute_dimension_completion(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """单维度（core 或某 profile）completion 三态。

    complete   = 全部 applicable 且 level 为 core/conditional 的 obligations 为 covered/waived（waiver 三元组有效）；
    blocked    = 任一 applicable obligation（不限 level）applicability=unknown 或 status=unknown；
    incomplete = 无 unknown 但存在 missing 的 applicable core/conditional obligation。
    recommended 的 missing 不参与；recommended 的 unknown 仍阻塞。
    waived 无有效 waiver 三元组按 missing 计。
    """
    blocking_reasons: list[str] = []
    missing_ids: list[str] = []
    for row in rows:
        if row["applicability"] == "not_applicable":
            continue
        if row["applicability"] == "unknown":
            blocking_reasons.append(f"applicability unknown：{row['key']}")
            continue
        status = row["status"]
        if status == "unknown":
            blocking_reasons.append(f"status unknown：{row['key']}")
            continue
        effective_status = status
        if status == "waived" and not waiver_is_valid(row.get("waiver")):
            effective_status = "missing"
        if effective_status == "missing" and row["level"] in ("core", "conditional"):
            missing_ids.append(row["key"])
    if blocking_reasons:
        return {"status": "blocked", "blocking_reasons": sorted(blocking_reasons)}
    if missing_ids:
        return {
            "status": "incomplete",
            "blocking_reasons": ["存在 missing 的 applicable core/conditional obligation：" + ", ".join(sorted(missing_ids))],
        }
    return {"status": "complete", "blocking_reasons": []}


# ---------- 主求值 ----------

def load_artifact(path: Path, label: str, expected_type_key: str) -> tuple[dict[str, Any], bytes]:
    obj, raw = load_json_file(path, label)
    if not isinstance(obj, dict):
        raise EvaluationError(f"{label} 顶层必须是 JSON object")
    if expected_type_key not in obj:
        raise EvaluationError(f"{label} 缺少 {expected_type_key} 字段")
    return obj, raw


def evaluate(
    core: dict[str, Any],
    core_raw: bytes,
    profiles: dict[str, tuple[dict[str, Any], bytes]],
    input_obj: object,
    supported_major: int,
) -> dict[str, Any]:
    major = parse_semver_major(core.get("contract_version"))
    if major != supported_major:
        raise EvaluationError(
            f"unsupported MAJOR：contract major={major}，consumer supported major={supported_major}；必须 fail closed"
        )
    core_predicates = core.get("predicates")
    core_capabilities = core.get("capabilities")
    core_obligations = core.get("obligations")
    if not isinstance(core_predicates, dict) or not isinstance(core_capabilities, dict) or not isinstance(core_obligations, list):
        raise EvaluationError("core artifact 缺少 predicates/capabilities/obligations 结构")

    if not isinstance(input_obj, dict):
        raise EvaluationError("input JSON 顶层必须是对象")
    facts_input = input_obj.get("predicates") or {}
    if not isinstance(facts_input, dict):
        raise EvaluationError("input.predicates 必须是对象")
    enabled = input_obj.get("enabled_profiles") or []
    if not isinstance(enabled, list):
        raise EvaluationError("input.enabled_profiles 必须是数组")
    rows_input = input_obj.get("obligation_rows") or []
    if not isinstance(rows_input, list):
        raise EvaluationError("input.obligation_rows 必须是数组")
    project_mappings = input_obj.get("mappings") or {}
    if not isinstance(project_mappings, dict):
        raise EvaluationError("input.mappings 必须是对象")

    # 启用 profile 的合并：predicates/capabilities 命名空间键直接合并，obligations 以 scope 区分。
    merged_predicates: dict[str, Any] = dict(core_predicates)
    merged_capabilities: dict[str, Any] = dict(core_capabilities)
    profile_defaults: dict[str, str] = {}
    scoped_obligations: list[dict[str, Any]] = []
    for ob in core_obligations:
        scoped_obligations.append({"scope": "core", "artifact": ob})

    enabled_profiles_meta: list[dict[str, Any]] = []
    for pid in enabled:
        if pid not in profiles:
            raise EvaluationError(f"enabled profile `{pid}` 未提供 artifact（--profile）；无证据不得假设 opt-in")
        pobj, praw = profiles[pid]
        if pobj.get("id") != pid:
            raise EvaluationError(f"profile artifact id `{pobj.get('id')}` 与启用声明 `{pid}` 不一致")
        if 2 not in (pobj.get("compatible_core_majors") or []):
            raise EvaluationError(f"profile `{pid}` 不兼容 core MAJOR 2；必须 fail closed")
        merged_predicates.update(pobj.get("predicates") or {})
        merged_capabilities.update(pobj.get("capabilities") or {})
        profile_defaults.update(pobj.get("default_mappings") or {})
        for ob in pobj.get("obligations") or []:
            scoped_obligations.append({"scope": pid, "artifact": ob})
        enabled_profiles_meta.append(
            {
                "id": pid,
                "version": pobj.get("version"),
                "sha256": canonical_sha256_bytes(praw),
                "spec_sha256": (pobj.get("spec_document") or {}).get("sha256"),
            }
        )

    facts: dict[str, str] = {}
    unknown_fact_keys: list[str] = []
    for key, value in facts_input.items():
        if key not in merged_predicates:
            unknown_fact_keys.append(str(key))
        else:
            facts[str(key)] = normalize_fact_value(str(key), value)
    if unknown_fact_keys:
        raise EvaluationError(f"input.predicates 含未注册谓词：{', '.join(sorted(unknown_fact_keys))}")

    # obligation rows 索引：(scope, id) 二元组联合键。
    status_index: dict[tuple[str, str], dict[str, Any]] = {}
    for row in rows_input:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str) or not isinstance(row.get("scope"), str):
            raise EvaluationError("obligation_rows 元素必须含字符串 id 与 scope")
        status = row.get("status")
        if status not in VALID_OBLIGATION_STATUS:
            raise EvaluationError(f"obligation_rows[{row['scope']}/{row['id']}] status 非法：{status!r}")
        status_index[(row["scope"], row["id"])] = row

    evaluated: list[dict[str, Any]] = []
    dimension_rows: dict[str, list[dict[str, Any]]] = {}
    seen_keys: set[tuple[str, str]] = set()
    for entry in scoped_obligations:
        scope = entry["scope"]
        ob = entry["artifact"]
        ob_id = ob.get("id")
        if not isinstance(ob_id, str) or not ob_id:
            raise EvaluationError(f"{scope} artifact 含无 id obligation")
        key = (scope, ob_id)
        if key in seen_keys:
            raise EvaluationError(f"重复 obligation 键 {scope}/{ob_id}；禁止跨 scope 合并")
        seen_keys.add(key)
        applies = ob.get("applies_when")
        if applies is None:
            applicability = "applicable"
        else:
            result = eval_applies_when(applies, merged_predicates, facts)
            applicability = {TRI_TRUE: "applicable", TRI_FALSE: "not_applicable", TRI_UNKNOWN: "unknown"}[result]
        row_in = status_index.get(key)
        if row_in is not None:
            status = row_in["status"]
            waiver = row_in.get("waiver")
        else:
            status = TRI_UNKNOWN  # 无行即未评估——unknown 阻塞，fail-safe 方向
            waiver = None
        level = ob.get("level")
        if level not in ("core", "conditional", "recommended"):
            raise EvaluationError(f"obligation {scope}/{ob_id} level 非法：{level!r}")
        record = {
            "key": f"{scope}/{ob_id}",
            "scope": scope,
            "id": ob_id,
            "level": level,
            "applicability": applicability,
            "status": status,
            "waiver": waiver,
        }
        evaluated.append(record)
        dimension_rows.setdefault(scope, []).append(record)

    completion: dict[str, Any] = {}
    for scope, rows in dimension_rows.items():
        completion[scope] = compute_dimension_completion(rows)

    return {
        "contract": {
            "contract_version": core.get("contract_version"),
            "sha256": canonical_sha256_bytes(core_raw),
            "supported_major": supported_major,
            "compatibility": "compatible",
        },
        "enabled_profiles": enabled_profiles_meta,
        "predicates": {
            name: {"value": facts.get(name, TRI_UNKNOWN), "source": "provided" if name in facts else "missing"}
            for name in sorted(merged_predicates)
        },
        "mappings": resolve_mappings(merged_capabilities, profile_defaults, project_mappings),
        "obligations": evaluated,
        "completion": completion,
    }


def main() -> int:
    configure_stdio_utf8()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core", required=True, help="core contract artifact 路径")
    parser.add_argument("--input", required=True, help="求值输入 JSON 路径")
    parser.add_argument("--profile", action="append", default=[], help="profile artifact 路径（可重复）")
    parser.add_argument("--supported-major", type=int, required=True, help="consumer 显式支持的 contract MAJOR 版本")
    parser.add_argument("--strict", action="store_true", help="任一维度 completion 非 complete 时以 1 退出")
    parser.add_argument("--pretty", action="store_true", help="缩进输出 JSON")
    args = parser.parse_args()

    try:
        core, core_raw = load_artifact(Path(args.core).resolve(), "core artifact", "contract_type")
        profiles: dict[str, tuple[dict[str, Any], bytes]] = {}
        for p in args.profile:
            pobj, praw = load_artifact(Path(p).resolve(), "profile artifact", "profile_type")
            pid = pobj.get("id")
            if not isinstance(pid, str):
                raise EvaluationError(f"profile artifact `{p}` 缺少字符串 id")
            profiles[pid] = (pobj, praw)
        input_obj, _ = load_json_file(Path(args.input).resolve(), "input")
        result = evaluate(core, core_raw, profiles, input_obj, args.supported_major)
    except EvaluationError as exc:
        print(f"governance contract v2 求值失败：{exc}", file=sys.stderr)
        return 1

    json.dump(result, sys.stdout, ensure_ascii=False, indent=2 if args.pretty else None, sort_keys=True)
    sys.stdout.write("\n")
    if args.strict:
        for dimension in result["completion"].values():
            if dimension["status"] != "complete":
                return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
