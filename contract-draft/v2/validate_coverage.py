#!/usr/bin/env python3
"""governance contract v2 coverage artifact 校验（零依赖，协议一致性工具）。

校验内容：
1. 结构：闭字段集（核心定义字段）+ 开放 extensions（must-ignore 透传）、枚举闭集、
   `(scope, id)` 联合键唯一性；
2. 内部一致性（提供 --core/--profile 时）：coverage 申报的 completion 必须等于按
   spec 第 8.1 节规则从 obligation 行重算的结果——waived 无有效三元组按 missing 计、
   recommended missing 不参与、unknown 阻塞。
   声明与重算不一致即 consumer 生成物不可信，fail closed。

用法：
    python validate_coverage.py --coverage coverage.json
    python validate_coverage.py --coverage coverage.json --core core.json --profile profile.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
RFC3339_RE = re.compile(r"^\d{4}-\d{2}-\d{2}[Tt]\d{2}:\d{2}:\d{2}(\.\d+)?([Zz]|[+-]\d{2}:\d{2})$")
SEMVER_RE = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)")
EXTENSION_KEY_RE = re.compile(r"^[^.\s]+\.[^.\s]+")

VALID_SELECTED_BY = {"explicit_input", "decision_log", "coverage_pin", "default_prefer_v2"}
VALID_COMPANION_STATUS = {"available", "unavailable", "ambiguous", "incompatible"}
VALID_PROFILE_STATUS = {"enabled", "unavailable", "incompatible"}
VALID_OPT_IN_SOURCE = {"explicit_input", "decision_log", "reconfirmed_prompt"}
VALID_MAPPING_SOURCE = {"core_default", "profile_default", "project_custom"}
VALID_APPLICABILITY = {"applicable", "not_applicable", "unknown"}
VALID_OBLIGATION_STATUS = {"covered", "missing", "waived", "not_applicable", "unknown"}
VALID_COMPLETION_STATUS = {"complete", "blocked", "incomplete"}
VALID_EVIDENCE_TYPES = {"capability_mapping", "decision", "external_query", "human_review"}


def configure_stdio_utf8() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


class ValidationFailure(Exception):
    pass


def fail(msg: str) -> None:
    raise ValidationFailure(msg)


def check_closed_keys(obj: dict[str, Any], allowed: set[str], where: str) -> None:
    extra = sorted(set(obj) - allowed)
    if extra:
        fail(f"{where} 含核心定义字段集之外的键（closed validation）：{', '.join(extra)}")


def check_extensions(obj: object, where: str) -> None:
    if not isinstance(obj, dict):
        fail(f"{where} 缺失或不是 object")
    for key in obj:
        if not EXTENSION_KEY_RE.match(str(key)):
            fail(f"{where} 键 `{key}` 不满足 `<owner>.<name>` 形态")


def waiver_is_valid(waiver: object) -> bool:
    return (
        isinstance(waiver, dict)
        and bool(waiver.get("approved_by"))
        and bool(waiver.get("evidence"))
        and bool(waiver.get("revisit_when"))
    )


def recompute_dimension(rows: list[dict[str, Any]], levels: dict[str, str]) -> str:
    """按 spec 第 8.1 节重算单维度 completion；levels 提供 (scope/id) -> level。"""
    blocked = False
    missing_core: list[str] = []
    for row in rows:
        if row["applicability"] == "not_applicable":
            continue
        if row["applicability"] == "unknown" or row["status"] == "unknown":
            blocked = True
            continue
        status = row["status"]
        if status == "waived" and not waiver_is_valid(row.get("waiver")):
            status = "missing"
        level = levels.get(f"{row['scope']}/{row['id']}")
        if status == "missing" and level in ("core", "conditional"):
            missing_core.append(f"{row['scope']}/{row['id']}")
    if blocked:
        return "blocked"
    if missing_core:
        return "incomplete"
    return "complete"


def validate_structure(coverage: dict[str, Any]) -> None:
    check_closed_keys(
        coverage,
        {"artifact_type", "schema_version", "generated_at", "protocol", "companion", "profiles",
         "mappings", "predicates", "obligations", "completion", "project_specific_extensions", "extensions"},
        "coverage",
    )
    if coverage.get("artifact_type") != "agents-md-governance.coverage":
        fail(f"artifact_type 非法：{coverage.get('artifact_type')!r}")
    sv = coverage.get("schema_version")
    if not isinstance(sv, str) or not SEMVER_RE.match(sv) or not sv.startswith("2."):
        fail(f"schema_version 必须是 2.x SemVer：{sv!r}")
    if not isinstance(coverage.get("generated_at"), str) or not RFC3339_RE.match(coverage["generated_at"]):
        fail("generated_at 必须是 RFC3339 时间戳")

    protocol = coverage.get("protocol")
    if not isinstance(protocol, dict):
        fail("protocol 缺失或不是 object")
    check_closed_keys(protocol, {"major", "selected_by", "pin_ref"}, "protocol")
    if protocol.get("major") != 2:
        fail(f"protocol.major 必须为 2（v2 coverage）；v1 artifact 无 protocol 字段，不应用本校验器：{protocol.get('major')!r}")
    if protocol.get("selected_by") not in VALID_SELECTED_BY:
        fail(f"protocol.selected_by 非法：{protocol.get('selected_by')!r}")
    if "pin_ref" in protocol and not isinstance(protocol["pin_ref"], str):
        fail("protocol.pin_ref 必须是字符串")

    companion = coverage.get("companion")
    if not isinstance(companion, dict):
        fail("companion 缺失或不是 object")
    check_closed_keys(companion, {"name", "status", "contract_version", "contract_sha256"}, "companion")
    if not isinstance(companion.get("name"), str) or not companion["name"]:
        fail("companion.name 缺失")
    if companion.get("status") not in VALID_COMPANION_STATUS:
        fail(f"companion.status 非法：{companion.get('status')!r}")
    if not isinstance(companion.get("contract_version"), str):
        fail("companion.contract_version 必须是字符串")
    sha = companion.get("contract_sha256")
    if not isinstance(sha, str) or not SHA256_RE.fullmatch(sha):
        fail("companion.contract_sha256 必须是 64 位小写 hex")
    if companion["status"] != "available" and coverage.get("completion", {}).get("core", {}).get("status") == "complete":
        fail("companion 非 available 不得声称 core complete（继承 v1 诚实语义）")

    profiles = coverage.get("profiles")
    if not isinstance(profiles, list):
        fail("profiles 缺失或不是 array")
    seen_profiles: set[str] = set()
    for index, prof in enumerate(profiles):
        w = f"profiles[{index}]"
        if not isinstance(prof, dict):
            fail(f"{w} 不是 object")
        check_closed_keys(prof, {"id", "version", "sha256", "spec_sha256", "status", "opt_in_source"}, w)
        pid = prof.get("id")
        if not isinstance(pid, str) or not pid:
            fail(f"{w}.id 缺失")
        if pid in seen_profiles:
            fail(f"{w} 重复 profile id `{pid}`")
        seen_profiles.add(pid)
        if not isinstance(prof.get("version"), str) or not SEMVER_RE.match(prof["version"]):
            fail(f"{w}.version 必须是 SemVer")
        for field in ("sha256", "spec_sha256"):
            if not isinstance(prof.get(field), str) or not SHA256_RE.fullmatch(prof[field]):
                fail(f"{w}.{field} 必须是 64 位小写 hex")
        if prof.get("status") not in VALID_PROFILE_STATUS:
            fail(f"{w}.status 非法：{prof.get('status')!r}")
        if prof.get("opt_in_source") not in VALID_OPT_IN_SOURCE:
            fail(f"{w}.opt_in_source 非法：{prof.get('opt_in_source')!r}")

    mappings = coverage.get("mappings")
    if not isinstance(mappings, dict):
        fail("mappings 缺失或不是 object——mapping 是 v2 一等机器语义")
    for name, entry in mappings.items():
        w = f"mappings[{name}]"
        if not isinstance(entry, dict):
            fail(f"{w} 不是 object")
        check_closed_keys(entry, {"value", "source", "evidence"}, w)
        if "value" not in entry:
            fail(f"{w}.value 缺失")
        if not isinstance(entry["value"], (str, list)):
            fail(f"{w}.value 必须是字符串或 any_of 数组")
        if entry.get("source") not in VALID_MAPPING_SOURCE:
            fail(f"{w}.source 非法：{entry.get('source')!r}")

    predicates = coverage.get("predicates")
    if not isinstance(predicates, dict):
        fail("predicates 缺失或不是 object")
    for name, entry in predicates.items():
        w = f"predicates[{name}]"
        if not isinstance(entry, dict):
            fail(f"{w} 不是 object")
        check_closed_keys(entry, {"value", "source", "evidence"}, w)
        if entry.get("value") not in (True, False, "unknown"):
            fail(f"{w}.value 必须是 true/false 布尔或 'unknown'：{entry.get('value')!r}")

    obligations = coverage.get("obligations")
    if not isinstance(obligations, list):
        fail("obligations 缺失或不是 array")
    seen_keys: set[tuple[str, str]] = set()
    for index, ob in enumerate(obligations):
        w = f"obligations[{index}]"
        if not isinstance(ob, dict):
            fail(f"{w} 不是 object")
        check_closed_keys(ob, {"id", "scope", "applicability", "status", "evidence", "waiver"}, w)
        if not isinstance(ob.get("id"), str) or not ob["id"]:
            fail(f"{w}.id 缺失")
        if not isinstance(ob.get("scope"), str) or not ob["scope"]:
            fail(f"{w}.scope 缺失")
        key = (ob["scope"], ob["id"])
        if key in seen_keys:
            fail(f"{w} 重复 (scope,id) 键 {key[0]}/{key[1]}——禁止跨 scope 合并")
        seen_keys.add(key)
        if ob.get("applicability") not in VALID_APPLICABILITY:
            fail(f"{w}.applicability 非法：{ob.get('applicability')!r}")
        if ob.get("status") not in VALID_OBLIGATION_STATUS:
            fail(f"{w}.status 非法：{ob.get('status')!r}")
        if ob["applicability"] == "not_applicable" and ob["status"] not in ("not_applicable", "unknown"):
            fail(f"{w} applicability 为 not_applicable 时 status 不得为 {ob['status']!r}（客观不适用不得冒充覆盖）")
        if "evidence" in ob:
            if not isinstance(ob["evidence"], list):
                fail(f"{w}.evidence 必须是数组")
            for eindex, ev in enumerate(ob["evidence"]):
                if not isinstance(ev, dict):
                    fail(f"{w}.evidence[{eindex}] 不是 object")
                check_closed_keys(ev, {"type", "value", "note"}, f"{w}.evidence[{eindex}]")
                etype = ev.get("type")
                if not isinstance(etype, str) or not etype:
                    fail(f"{w}.evidence[{eindex}].type 缺失")
                # evidence type 不闭集枚举：未知类型不使 coverage 非法（与 requirement 类型同一 forward-compat 哲学）。
        if ob.get("status") == "waived" and not waiver_is_valid(ob.get("waiver")):
            # 不直接失败——按 missing 计入重算；但若申报 completion 把它当 covered 处理，重算比对会捕获。
            pass

    completion = coverage.get("completion")
    if not isinstance(completion, dict):
        fail("completion 缺失或不是 object")
    check_closed_keys(completion, {"core", "profiles"}, "completion")
    if not isinstance(completion.get("core"), dict):
        fail("completion.core 缺失")
    check_closed_keys(completion["core"], {"status", "blocking_reasons"}, "completion.core")
    if completion["core"].get("status") not in VALID_COMPLETION_STATUS:
        fail(f"completion.core.status 非法：{completion['core'].get('status')!r}")
    if not isinstance(completion["core"].get("blocking_reasons"), list):
        fail("completion.core.blocking_reasons 必须是数组")
    comp_profiles = completion.get("profiles")
    if not isinstance(comp_profiles, dict):
        fail("completion.profiles 必须是 object")
    for pid, entry in comp_profiles.items():
        if not isinstance(entry, dict):
            fail(f"completion.profiles[{pid}] 不是 object")
        check_closed_keys(entry, {"status", "blocking_reasons"}, f"completion.profiles[{pid}]")
        if entry.get("status") not in VALID_COMPLETION_STATUS:
            fail(f"completion.profiles[{pid}].status 非法")
        if not isinstance(entry.get("blocking_reasons"), list):
            fail(f"completion.profiles[{pid}].blocking_reasons 必须是数组")

    if not isinstance(coverage.get("project_specific_extensions"), list):
        fail("project_specific_extensions 必须是数组")
    check_extensions(coverage.get("extensions"), "extensions")


def validate_consistency(coverage: dict[str, Any], levels: dict[str, str]) -> list[str]:
    """重算 completion 并与申报值比对。levels：scope/id -> level（来自 core/profile artifacts）。"""
    notes: list[str] = []
    rows = coverage["obligations"]
    unknown_refs = [f"{ob['scope']}/{ob['id']}" for ob in rows if f"{ob['scope']}/{ob['id']}" not in levels]
    if unknown_refs:
        fail(f"coverage obligations 引用 artifact 中不存在的 obligation：{', '.join(sorted(set(unknown_refs)))}")
    by_dimension: dict[str, list[dict[str, Any]]] = {}
    for ob in rows:
        by_dimension.setdefault(ob["scope"], []).append(ob)
    declared_core = coverage["completion"]["core"]["status"]
    if "core" not in by_dimension:
        fail("coverage 缺少 core scope 的 obligation 行")
    recomputed_core = recompute_dimension(by_dimension.get("core", []), levels)
    if recomputed_core != declared_core:
        fail(f"completion.core 申报 {declared_core}，按 spec 8.1 重算为 {recomputed_core}——生成物内部不一致")
    notes.append(f"completion.core 申报值与重算一致（{declared_core}）")
    for scope, dim_rows in by_dimension.items():
        if scope == "core":
            continue
        declared = coverage["completion"].get("profiles", {}).get(scope, {}).get("status")
        if declared is None:
            fail(f"coverage 含 scope `{scope}` 的 obligation 行，但 completion.profiles 缺少对应维度")
        recomputed = recompute_dimension(dim_rows, levels)
        if recomputed != declared:
            fail(f"completion.profiles[{scope}] 申报 {declared}，重算为 {recomputed}——生成物内部不一致")
        notes.append(f"completion.profiles[{scope}] 申报值与重算一致（{declared}）")
    return notes


def load_json(path: Path, label: str) -> dict[str, Any]:
    try:
        obj = json.loads(path.read_bytes().decode("utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValidationFailure(f"{label} 无法读取或解析：{exc}") from exc
    if not isinstance(obj, dict):
        raise ValidationFailure(f"{label} 顶层必须是 JSON object")
    return obj


def main() -> int:
    configure_stdio_utf8()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--coverage", required=True, help="coverage artifact 路径")
    parser.add_argument("--core", default=None, help="core artifact 路径（提供后做 completion 一致性重算）")
    parser.add_argument("--profile", action="append", default=[], help="profile artifact 路径（可重复）")
    args = parser.parse_args()

    try:
        coverage = load_json(Path(args.coverage).resolve(), "coverage")
        validate_structure(coverage)
        notes = ["结构校验通过"]
        if args.core:
            core = load_json(Path(args.core).resolve(), "core artifact")
            levels: dict[str, str] = {}
            for ob in core.get("obligations") or []:
                levels[f"core/{ob['id']}"] = ob["level"]
            for p in args.profile:
                pobj = load_json(Path(p).resolve(), "profile artifact")
                pid = pobj.get("id")
                for ob in pobj.get("obligations") or []:
                    levels[f"{pid}/{ob['id']}"] = ob["level"]
            notes.extend(validate_consistency(coverage, levels))
    except ValidationFailure as exc:
        print(f"coverage 校验失败：{exc}", file=sys.stderr)
        return 1

    print(f"coverage 校验通过：{Path(args.coverage).name}")
    for note in notes:
        print(f"  - {note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
