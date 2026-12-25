#!/usr/bin/env python3
"""governance contract v2 core/profile artifact 一致性校验（零依赖，协议一致性工具）。

校验内容：
1. 结构：闭字段集、类型、枚举（core schema 语义的参考实现表达）；
2. 交叉引用：applies_when 只引用已注册谓词；capability_mapping 只引用已注册 capability；
   profile 的 predicates/capabilities 键必须带 `<profile-id>:` 命名空间且无死注册；
3. spec_ref 锚点：必须解析到 spec prose 中 normativity 为 normative 的小节
   （recommended 级 obligation 可为 recommended 小节）——含 normativity 标记体系的机器解析
   （fenced code 剔除、继承与回落规则，spec 第 9.1/9.2 节）；
4. spec_document 配对：path 相对 skill-root 解析，sha256 必须等于文件原始字节 SHA-256。

用法（在 <skill-root>/contract/v2/ 目录执行）：
    python validate_core.py --artifact core.json
    python validate_core.py --artifact ../../profiles/git-identity-governance/profile.json --core core.json

active artifact 位于 <skill-root>/contract/v2/ 内，缺省按上溯三级推断 skill-root；
artifact 位于 skill-root 之外时必须显式提供 --skill-root（spec 第 2.2 节机器解析规则）。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any

SEMVER_RE = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)"
    r"(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
    r"(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$"
)

VALID_KINDS = {"path", "mechanism"}
VALID_LEVELS = {"core", "conditional", "recommended"}
VALID_NORMATIVITY = {"normative", "recommended", "informative", "example"}
REQUIREMENT_KEYS = {"type", "capability", "value"}
EXTENSION_KEY_RE = re.compile(r"^[^.\s]+\.[^.\s]+")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
MARKER_RE = re.compile(r"^<!--\s*normativity:\s*(\w+)\s*-->\s*$")
DEFAULT_MARKER_RE = re.compile(r"^<!--\s*normativity-default:\s*(\w+)\s*-->\s*$")


def configure_stdio_utf8() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


class ValidationFailure(Exception):
    pass


def github_slug(text: str) -> str:
    """GitHub 风格 anchor slug：小写、空格转连字符、去除标点、连字符/下划线保留、
    非 ASCII（如中文）按字符保留。输入为渲染后文本（反引号等行内格式已剥离）。"""
    text = text.strip().lower()
    out: list[str] = []
    for ch in text:
        if ch == " ":
            out.append("-")
        elif ch in "-_":
            out.append(ch)
        elif unicodedata.category(ch).startswith("P"):
            continue
        elif unicodedata.category(ch) in ("Cc", "Cf", "Zs"):
            continue
        else:
            out.append(ch)
    return "".join(out)


def strip_inline_markdown(text: str) -> str:
    """剥离行内格式得到渲染文本：反引号、星号、链接语法只留可见文本。"""
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = text.replace("**", "").replace("__", "")
    return text


def strip_fenced_code(lines: list[str]) -> list[str]:
    """剔除 fenced code block（``` 围栏）内容——围栏内标记文本只是示例，不参与解析。"""
    out: list[str] = []
    in_fence = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            out.append(line)
    return out


class SectionNormativity:
    """spec prose 的 normativity 解析结果：anchor slug -> (effective_normativity, heading_line)。"""

    def __init__(self, markdown_text: str) -> None:
        lines = strip_fenced_code(markdown_text.split("\n"))
        self.file_default = "informative"
        self.anchors: dict[str, tuple[str, int]] = {}
        # 先扫描文件级默认值（首个标题前）
        for line in lines:
            if HEADING_RE.match(line):
                break
            m = DEFAULT_MARKER_RE.match(line.strip())
            if m and m.group(1) in VALID_NORMATIVITY:
                self.file_default = m.group(1)
        # 解析小节树：每个标题的有效标记 = 自身或最近祖先的标记，全无则文件默认。
        # 用栈维护各级标题的标记状态。
        stack: list[tuple[int, str | None]] = []  # (level, own_marker_or_none)
        i = 0
        while i < len(lines):
            line = lines[i]
            hm = HEADING_RE.match(line)
            if not hm:
                i += 1
                continue
            level = len(hm.group(1))
            heading_text = strip_inline_markdown(hm.group(2))
            slug = github_slug(heading_text)
            # 首个非空行是否为 normativity 标记
            own_marker: str | None = None
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines):
                mm = MARKER_RE.match(lines[j].strip())
                if mm and mm.group(1) in VALID_NORMATIVITY:
                    own_marker = mm.group(1)
            while stack and stack[-1][0] >= level:
                stack.pop()
            effective = own_marker
            if effective is None:
                for _, ancestor_marker in reversed(stack):
                    if ancestor_marker is not None:
                        effective = ancestor_marker
                        break
            if effective is None:
                effective = self.file_default
            if slug and slug not in self.anchors:
                self.anchors[slug] = (effective, i + 1)
            stack.append((level, own_marker))
            i += 1

    def resolve(self, anchor: str) -> tuple[str, int] | None:
        return self.anchors.get(anchor.lstrip("#"))


# ---------- 结构校验辅助 ----------

def fail(msg: str) -> None:
    raise ValidationFailure(msg)


def check_closed_keys(obj: dict[str, Any], allowed: set[str], where: str) -> None:
    extra = sorted(set(obj) - allowed)
    if extra:
        fail(f"{where} 含核心定义字段集之外的键（closed validation）：{', '.join(extra)}")


def check_semver(value: object, where: str) -> None:
    if not isinstance(value, str) or not SEMVER_RE.fullmatch(value):
        fail(f"{where} 不是合法 SemVer：{value!r}")


def check_spec_document(obj: object, where: str) -> dict[str, str]:
    if not isinstance(obj, dict):
        fail(f"{where} 缺失或不是 object")
    check_closed_keys(obj, {"path", "sha256"}, where)
    if not isinstance(obj.get("path"), str) or not obj["path"]:
        fail(f"{where}.path 缺失或不是非空字符串")
    sha = obj.get("sha256")
    if not isinstance(sha, str) or not SHA256_RE.fullmatch(sha):
        fail(f"{where}.sha256 必须是 64 位小写 hex")
    return {"path": obj["path"], "sha256": sha}


def check_predicates(obj: object, where: str) -> dict[str, Any]:
    if not isinstance(obj, dict):
        fail(f"{where} 缺失或不是 object")
    for name, pred in obj.items():
        if not isinstance(pred, dict):
            fail(f"{where}.{name} 不是 object")
        check_closed_keys(pred, {"type", "unknown", "question"}, f"{where}.{name}")
        if pred.get("type") != "boolean":
            fail(f"{where}.{name}.type 目前只支持 boolean")
        if pred.get("unknown") != "blocks_completion":
            fail(f"{where}.{name}.unknown 目前只支持 blocks_completion")
        if not isinstance(pred.get("question"), str) or not pred["question"]:
            fail(f"{where}.{name}.question 缺失")
    return obj


def check_capabilities(obj: object, where: str) -> dict[str, Any]:
    if not isinstance(obj, dict):
        fail(f"{where} 缺失或不是 object")
    for name, cap in obj.items():
        if not isinstance(cap, dict):
            fail(f"{where}.{name} 不是 object")
        check_closed_keys(cap, {"description", "kind", "default", "overridable"}, f"{where}.{name}")
        if cap.get("kind") not in VALID_KINDS:
            fail(f"{where}.{name}.kind 必须是 path|mechanism，实际 {cap.get('kind')!r}")
        if not isinstance(cap.get("description"), str) or not cap["description"]:
            fail(f"{where}.{name}.description 缺失")
        default = cap.get("default")
        if default is not None:
            if isinstance(default, str):
                pass
            elif isinstance(default, list) and default and all(isinstance(x, str) for x in default):
                pass  # any_of 形态：数组，consumer 按序取第一个存在的映射目标
            else:
                fail(f"{where}.{name}.default 必须是 null、字符串或非空字符串数组（any_of）")
        if not isinstance(cap.get("overridable"), bool):
            fail(f"{where}.{name}.overridable 必须是布尔")
    return obj


def iter_expression_predicates(node: object, output: set[str] | None = None) -> set[str]:
    if output is None:
        output = set()
    if isinstance(node, str):
        output.add(node)
        return output
    if isinstance(node, dict) and len(node) == 1:
        op, operand = next(iter(node.items()))
        if op in ("any", "all") and isinstance(operand, list):
            for child in operand:
                iter_expression_predicates(child, output)
        elif op == "not":
            iter_expression_predicates(operand, output)
    return output


def check_expression_shape(node: object, where: str) -> None:
    if isinstance(node, str):
        return
    if not isinstance(node, dict) or len(node) != 1:
        fail(f"{where} 必须是字符串谓词或单键 any/all/not 对象")
    op, operand = next(iter(node.items()))
    if op in ("any", "all"):
        if not isinstance(operand, list) or not operand:
            fail(f"{where}.{op} 必须是非空数组")
        for index, child in enumerate(operand):
            check_expression_shape(child, f"{where}.{op}[{index}]")
    elif op == "not":
        check_expression_shape(operand, f"{where}.not")
    else:
        fail(f"{where} 不支持的操作 `{op}`")


def check_obligations(
    obj: object,
    where: str,
    registered_predicates: set[str],
    registered_capabilities: set[str],
    bare_predicate_mode: str = "strict",
) -> list[dict[str, Any]]:
    if not isinstance(obj, list):
        fail(f"{where} 缺失或不是 array")
    seen: set[str] = set()
    for index, ob in enumerate(obj):
        w = f"{where}[{index}]"
        if not isinstance(ob, dict):
            fail(f"{w} 不是 object")
        check_closed_keys(ob, {"id", "title", "level", "applies_when", "spec_ref", "requirements"}, w)
        ob_id = ob.get("id")
        if not isinstance(ob_id, str) or not ob_id:
            fail(f"{w}.id 缺失或不是非空字符串")
        if ob_id in seen:
            fail(f"{w} 重复 obligation id `{ob_id}`")
        seen.add(ob_id)
        if not isinstance(ob.get("title"), str) or not ob["title"]:
            fail(f"{w}（{ob_id}）.title 缺失")
        if ob.get("level") not in VALID_LEVELS:
            fail(f"{w}（{ob_id}）.level 必须是 core|conditional|recommended")
        if not isinstance(ob.get("spec_ref"), str) or "#" not in ob.get("spec_ref", ""):
            fail(f"{w}（{ob_id}）.spec_ref 必须是 `<path>#<anchor>` 形态")
        if ob.get("level") == "core" and "applies_when" in ob:
            fail(f"{w}（{ob_id}）level 为 core 不得有 applies_when（语义见 obligation_levels.core）")
        if "applies_when" in ob:
            check_expression_shape(ob["applies_when"], f"{w}（{ob_id}）.applies_when")
            for pred in sorted(iter_expression_predicates(ob["applies_when"])):
                if pred not in registered_predicates:
                    if bare_predicate_mode == "skip" and ":" not in pred:
                        continue  # 无前缀引用视为 core 谓词，存在性留待求值期 fail closed 或 --core 全量校验
                    fail(f"{w}（{ob_id}）.applies_when 引用未注册谓词 `{pred}`；必须 fail closed")
        reqs = ob.get("requirements")
        if not isinstance(reqs, list) or not reqs:
            fail(f"{w}（{ob_id}）.requirements 必须是非空数组")
        for rindex, req in enumerate(reqs):
            rw = f"{w}（{ob_id}）.requirements[{rindex}]"
            if not isinstance(req, dict):
                fail(f"{rw} 不是 object")
            check_closed_keys(req, REQUIREMENT_KEYS, rw)
            rtype = req.get("type")
            if not isinstance(rtype, str) or not rtype:
                fail(f"{rw}.type 缺失或不是非空字符串")
            # type 刻意不做闭集枚举校验：未知类型字符串不是 schema 失败（graceful degradation 归 consumer）。
            if rtype == "capability_mapping":
                cap = req.get("capability")
                if not isinstance(cap, str) or not cap:
                    fail(f"{rw} type 为 capability_mapping 必须有 capability 字符串")
                if cap not in registered_capabilities:
                    fail(f"{rw} 引用未注册 capability `{cap}`")
                if "value" in req:
                    fail(f"{rw} capability_mapping 不携带 value")
            elif rtype in ("decision", "external_query", "human_review"):
                if not isinstance(req.get("value"), str) or not req["value"]:
                    fail(f"{rw} type 为 {rtype} 必须有非空 value 字符串")
                if "capability" in req:
                    fail(f"{rw} {rtype} 不携带 capability")
    return obj


def check_extensions(obj: object, where: str) -> None:
    if not isinstance(obj, dict):
        fail(f"{where} 缺失或不是 object")
    for key in obj:
        if not EXTENSION_KEY_RE.match(str(key)):
            fail(f"{where} 键 `{key}` 不满足 `<owner>.<name>` 形态")


# ---------- 主校验 ----------

def validate_artifact(
    artifact: dict[str, Any],
    artifact_path: Path,
    skill_root: Path,
    core_predicates: set[str] | None = None,
) -> list[str]:
    notes: list[str] = []
    is_core = "contract_type" in artifact
    is_profile = "profile_type" in artifact
    if is_core == is_profile:
        fail("artifact 必须且只能含 contract_type 或 profile_type 之一")

    if is_core:
        if artifact["contract_type"] != "agents-md-governance.core-contract":
            fail(f"contract_type 非法：{artifact['contract_type']!r}")
        check_closed_keys(
            artifact,
            {"contract_type", "contract_version", "spec_document", "obligation_levels", "predicates", "capabilities", "obligations", "extensions"},
            "core artifact",
        )
        check_semver(artifact.get("contract_version"), "contract_version")
        levels = artifact.get("obligation_levels")
        if not isinstance(levels, dict) or sorted(levels) != ["conditional", "core", "recommended"]:
            fail("obligation_levels 必须且只能含 core/conditional/recommended 三键")
        label = "core"
    else:
        if artifact["profile_type"] != "agents-md-governance.profile":
            fail(f"profile_type 非法：{artifact['profile_type']!r}")
        check_closed_keys(
            artifact,
            {"profile_type", "id", "version", "description", "compatible_core_majors", "spec_document",
             "predicates", "capabilities", "obligations", "default_mappings", "narrows", "assets", "extensions"},
            "profile artifact",
        )
        pid = artifact.get("id")
        if not isinstance(pid, str) or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", pid or ""):
            fail(f"profile id 必须是 kebab-case 稳定 id：{pid!r}")
        check_semver(artifact.get("version"), "profile version")
        desc = artifact.get("description")
        if not isinstance(desc, str) or not desc:
            fail("profile description 缺失——必需字段，profile 的机器可读自介绍")
        if len(desc) > 1024:
            fail("profile description 超过 maxLength 1024")
        majors = artifact.get("compatible_core_majors")
        if not isinstance(majors, list) or not majors or not all(isinstance(x, int) for x in majors):
            fail("compatible_core_majors 必须是非空整数数组")
        label = f"profile `{pid}`"

    spec_doc = check_spec_document(artifact.get("spec_document"), "spec_document")
    predicates = check_predicates(artifact.get("predicates"), "predicates")
    capabilities = check_capabilities(artifact.get("capabilities"), "capabilities")
    registered_predicates = set(predicates)
    registered_capabilities = set(capabilities)
    if is_core:
        # core artifact 的 applies_when 只能引用 core 谓词。
        obligations = check_obligations(artifact.get("obligations"), "obligations", registered_predicates, registered_capabilities)
        for ob in obligations:
            if not ob["id"].startswith("core."):
                fail(f"core obligation id `{ob['id']}` 必须以 `core.` 开头")
    else:
        pid = artifact["id"]
        prefix = f"{pid}:"
        for name in predicates:
            if not str(name).startswith(prefix):
                fail(f"profile predicate `{name}` 必须带 `{prefix}` 命名空间")
        for name in capabilities:
            if not str(name).startswith(prefix):
                fail(f"profile capability `{name}` 必须带 `{prefix}` 命名空间")
        # profile obligation 的 applies_when 可引用 core 谓词（无前缀）或本 profile 谓词（带命名空间）。
        # core 谓词注册表权威在 core artifact，不在本校验器——不得硬编码；
        # 带命名空间前缀的引用必须指向本 profile 自己注册的谓词（可机检）；
        # 无前缀引用在缺省时不做存在性校验（求值期未注册谓词命中即 fail closed，spec 第 7.2 节），
        # 提供 --core 时按 core artifact 注册表全量校验。
        merged_predicates = set(predicates)
        obligations_raw = artifact.get("obligations")
        if not isinstance(obligations_raw, list):
            fail("profile obligations 缺失或不是 array")
        for index, ob in enumerate(obligations_raw):
            if isinstance(ob, dict) and "applies_when" in ob:
                for pred in sorted(iter_expression_predicates(ob["applies_when"])):
                    if ":" in pred and pred not in merged_predicates:
                        fail(f"obligations[{index}] applies_when 引用未注册的 profile 谓词 `{pred}`")
        if core_predicates is not None:
            obligations = check_obligations(
                obligations_raw,
                "obligations",
                registered_predicates | core_predicates,
                registered_capabilities,
            )
        else:
            obligations = check_obligations(
                obligations_raw,
                "obligations",
                registered_predicates,
                registered_capabilities,
                bare_predicate_mode="skip",
            )
        for ob in obligations:
            if ob["id"].startswith("core."):
                fail(f"profile obligation id `{ob['id']}` 不得占用 core. 命名空间")
            if ":" in ob["id"]:
                fail(f"profile obligation id `{ob['id']}` 是裸 id，不得带命名空间冒号")
        # 无死注册：每个自有 capability 必须被至少一条 obligation 的 requirement 直接引用。
        referenced: set[str] = set()
        for ob in obligations:
            for req in ob.get("requirements", []):
                if req.get("type") == "capability_mapping" and req.get("capability"):
                    referenced.add(req["capability"])
        for name in capabilities:
            if name not in referenced:
                fail(f"profile capability `{name}` 未被任何 obligation 引用——死注册禁止（spec 第 6.1 节）")
        # narrows 元素形态
        narrows = artifact.get("narrows")
        if not isinstance(narrows, list) or not all(isinstance(x, str) and x.startswith("core.") for x in narrows):
            fail("narrows 必须是 core obligation id（`core.` 开头）字符串数组")
        if not isinstance(artifact.get("default_mappings"), dict):
            fail("default_mappings 必须是 object")
        assets = artifact.get("assets")
        if not isinstance(assets, dict):
            fail("assets 必须是 object")
        check_closed_keys(assets, {"references", "templates", "tools"}, "assets")
        for key in ("references", "templates"):
            if not isinstance(assets.get(key), list) or not all(isinstance(x, str) for x in assets[key]):
                fail(f"assets.{key} 必须是字符串数组")
        tools = assets.get("tools")
        if not isinstance(tools, list):
            fail("assets.tools 必须是数组")
        for tindex, tool in enumerate(tools):
            tw = f"assets.tools[{tindex}]"
            if not isinstance(tool, dict):
                fail(f"{tw} 不是 object")
            check_closed_keys(tool, {"id", "kind", "availability", "reference_location"}, tw)
            if tool.get("kind") not in ("checker", "hook", "reporter"):
                fail(f"{tw}.kind 必须是 checker|hook|reporter")
            if tool.get("availability") not in ("reference-implementation", "external"):
                fail(f"{tw}.availability 必须是 reference-implementation|external")
    check_extensions(artifact.get("extensions"), "extensions")

    # spec_document 配对与 spec_ref 锚点校验
    spec_path = skill_root / spec_doc["path"]
    if not spec_path.is_file():
        fail(f"spec_document.path 相对 skill-root 解析不存在：{spec_path}")
    actual = hashlib.sha256(spec_path.read_bytes()).hexdigest()
    if actual != spec_doc["sha256"]:
        fail(
            f"spec_document.sha256 配对失败：artifact 记录 {spec_doc['sha256'][:16]}…，"
            f"实际文件 {actual[:16]}…——prose 与 artifact 失步即 artifact 损坏"
        )
    notes.append(f"spec_document 配对一致：{spec_doc['path']} sha256={actual[:16]}…")

    markdown = spec_path.read_text(encoding="utf-8")
    sections = SectionNormativity(markdown)
    for ob in artifact.get("obligations", []):
        spec_ref = ob["spec_ref"]
        ref_path, _, anchor = spec_ref.partition("#")
        if ref_path != spec_doc["path"]:
            fail(f"obligation `{ob['id']}` 的 spec_ref 路径 `{ref_path}` 与 spec_document.path `{spec_doc['path']}` 不一致")
        resolved = sections.resolve(anchor)
        if resolved is None:
            fail(f"obligation `{ob['id']}` 的 spec_ref 锚点 `#{anchor}` 在 spec prose 中解析不到标题")
        normativity, line_no = resolved
        required = "recommended" if ob["level"] == "recommended" else "normative"
        ok = normativity in ("normative", "recommended") if required == "recommended" else normativity == "normative"
        if not ok:
            fail(
                f"obligation `{ob['id']}` 的 spec_ref 锚点 `#{anchor}`（第 {line_no} 行）解析到 {normativity} 小节，"
                f"但 level 为 {ob['level']} 要求 {required} 小节（spec 第 9.2 节）"
            )
    notes.append(f"spec_ref 锚点全部解析到合规 normativity 小节（{len(artifact.get('obligations', []))} 条 obligation）")
    return notes


def infer_skill_root(artifact_path: Path) -> Path | None:
    """activation 后 artifact 位于 <skill-root>/contract/v2/ 内，上溯三级即 skill-root。"""
    candidate = artifact_path.resolve().parent.parent.parent
    return candidate if candidate.is_dir() else None


def main() -> int:
    configure_stdio_utf8()
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--artifact", required=True, help="core.json 或 profile.json 路径")
    parser.add_argument(
        "--skill-root", default=None,
        help="skill-root 路径；artifact 位于 skill-root 之外时必须显式提供",
    )
    parser.add_argument("--core", default=None, help="core artifact 路径；校验 profile 时提供可对无前缀（core）谓词引用做全量校验")
    args = parser.parse_args()

    artifact_path = Path(args.artifact).resolve()
    if args.skill_root:
        skill_root = Path(args.skill_root).resolve()
    else:
        inferred = infer_skill_root(artifact_path)
        if inferred is None:
            print("无法推断 skill-root；draft 期请显式提供 --skill-root", file=sys.stderr)
            return 1
        skill_root = inferred

    try:
        raw = artifact_path.read_bytes()
        artifact = json.loads(raw.decode("utf-8"))
        if not isinstance(artifact, dict):
            raise ValidationFailure("artifact 顶层必须是 JSON object")
        core_predicates: set[str] | None = None
        if args.core:
            core_raw = Path(args.core).resolve().read_bytes()
            core_obj = json.loads(core_raw.decode("utf-8"))
            if not isinstance(core_obj, dict) or not isinstance(core_obj.get("predicates"), dict):
                raise ValidationFailure("--core artifact 缺少 predicates 结构")
            core_predicates = set(core_obj["predicates"])
        notes = validate_artifact(artifact, artifact_path, skill_root, core_predicates)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(f"artifact 无法读取或解析：{exc}", file=sys.stderr)
        return 1
    except ValidationFailure as exc:
        print(f"artifact 一致性校验失败：{exc}", file=sys.stderr)
        return 1

    print(f"artifact 一致性校验通过：{artifact_path.name}")
    for note in notes:
        print(f"  - {note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
