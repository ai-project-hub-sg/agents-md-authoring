#!/usr/bin/env python3
"""根据 authority registry 检查权威文档存在性与 forbidden stale phrases。"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from _console_output import configure_stdio_utf8

DEFAULT_EXCLUDES = {".git", "node_modules", ".venv", "venv", "dist", "build", "__pycache__"}


def relpath(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def is_excluded(path: Path, patterns: list[str]) -> bool:
    posix = path.as_posix()
    return any(path.match(pattern) or posix.startswith(pattern.rstrip("/**") + "/") for pattern in patterns)


def iter_markdown(root: Path, registry: dict) -> list[Path]:
    scan = registry.get("scan", {})
    excludes = scan.get("exclude", [])
    includes = scan.get("include") or ["**/*.md"]
    candidates = set()
    for pattern in includes:
        candidates.update(path for path in root.glob(pattern) if path.is_file())
    result = []
    for path in candidates:
        if path.suffix.lower() != ".md":
            continue
        rel = path.relative_to(root)
        if any(part in DEFAULT_EXCLUDES for part in rel.parts):
            continue
        if is_excluded(rel, excludes):
            continue
        result.append(path)
    return sorted(result)


def main() -> int:
    configure_stdio_utf8()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", default="docs/authority-registry.json")
    parser.add_argument("--root", default=".")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    registry_path = root / args.registry
    if not registry_path.exists():
        print(f"error: registry 不存在：{registry_path}", file=sys.stderr)
        return 2
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    errors: list[str] = []
    facts = registry.get("facts", [])
    if not facts:
        errors.append("registry 中没有任何 facts")
    if not isinstance(facts, list):
        errors.append("registry facts 必须是数组")
        facts = []

    required_keys = {"id", "description", "authority", "forbiddenElsewhere", "allowedIn"}
    seen_ids: set[str] = set()
    valid_facts: list[dict] = []
    for index, fact in enumerate(facts):
        label = f"facts[{index}]"
        if not isinstance(fact, dict):
            errors.append(f"{label} 必须是对象")
            continue
        missing = sorted(required_keys.difference(fact))
        if missing:
            errors.append(f"{label} 缺少必需键：{', '.join(missing)}")
            continue
        fact_id = fact.get("id")
        if not isinstance(fact_id, str) or not fact_id.strip():
            errors.append(f"{label} 的 id 必须是非空字符串")
            continue
        if fact_id in seen_ids:
            errors.append(f"fact {fact_id} 重复定义")
            continue
        seen_ids.add(fact_id)
        fact_valid = True
        if not isinstance(fact.get("description"), str) or not fact["description"].strip():
            errors.append(f"fact {fact_id} 的 description 必须是非空字符串")
            fact_valid = False
        if not isinstance(fact.get("authority"), str) or not fact["authority"].strip():
            errors.append(f"fact {fact_id} 的 authority 必须是非空字符串")
            fact_valid = False
        for key in ("forbiddenElsewhere", "allowedIn"):
            value = fact.get(key)
            if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
                errors.append(f"fact {fact_id} 的 {key} 必须是字符串数组")
                fact_valid = False
        if fact_valid:
            valid_facts.append(fact)

    for fact in valid_facts:
        authority = fact.get("authority")
        if not authority:
            errors.append(f"fact {fact.get('id', '<missing id>')} 缺少 authority")
            continue
        if not (root / authority).exists():
            errors.append(f"权威文档不存在：{authority}（{fact.get('id')}）")

    markdown_files = iter_markdown(root, registry)
    for fact in valid_facts:
        fact_id = fact.get("id", "<missing id>")
        allowed = set(fact.get("allowedIn", [])) | {fact.get("authority", "")}
        phrases = fact.get("forbiddenElsewhere", [])
        if not phrases:
            continue
        for path in markdown_files:
            rel = relpath(path, root)
            if rel in allowed:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            for lineno, line in enumerate(text.splitlines(), 1):
                for phrase in phrases:
                    if phrase and phrase in line:
                        errors.append(f"{rel}:{lineno}: forbidden stale phrase `{phrase}`，权威来源为 {fact.get('authority')}（{fact_id}）")

    if errors:
        print("文档权威来源检查失败：")
        print("\n".join(errors))
        return 1
    print("文档权威来源检查通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
