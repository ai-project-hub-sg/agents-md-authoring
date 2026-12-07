#!/usr/bin/env python3
"""根据 branch ownership registry 检查 feature 分支写权限与 main freshness。"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import subprocess
import sys
from pathlib import Path
from _console_output import configure_stdio_utf8

ALLOWED_STATUSES = {"active", "integrated", "inactive"}


def run(repo_root: Path, *args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=repo_root, text=True, encoding="utf-8", stderr=subprocess.DEVNULL).strip()


def match(path: str, pattern: str) -> bool:
    return fnmatch.fnmatchcase(path, pattern) or (pattern.endswith("/**") and path == pattern[:-3])


def overlaps(a: str, b: str) -> bool:
    if a == b:
        return True
    for x, y in ((a, b), (b, a)):
        if x.endswith("/**"):
            prefix = x[:-3].rstrip("/")
            if y == prefix or y.startswith(prefix + "/"):
                return True
            if y.endswith("/**") and y[:-3].rstrip("/").startswith(prefix + "/"):
                return True
    return False


def current_branch(repo_root: Path) -> str:
    return os.environ.get("GITHUB_HEAD_REF") or os.environ.get("GITHUB_REF_NAME") or run(repo_root, "branch", "--show-current")


def resolve_base_ref(repo_root: Path, base: str) -> str | None:
    for candidate in (f"origin/{base}", base):
        try:
            run(repo_root, "rev-parse", "--verify", candidate)
            return candidate
        except (subprocess.CalledProcessError, OSError):
            continue
    return None


def validate_registry(registry: dict) -> list[str]:
    failures: list[str] = []
    branches = registry.get("branches")
    if not isinstance(branches, dict):
        return ["registry 缺少对象字段 branches"]
    for name, cfg in branches.items():
        if not isinstance(cfg, dict):
            failures.append(f"{name}: 配置必须是对象")
            continue
        status = cfg.get("status")
        if status not in ALLOWED_STATUSES:
            failures.append(f"{name}: unsupported branch status {status!r}")
        if not isinstance(cfg.get("write", []), list):
            failures.append(f"{name}: write 必须是数组")
    active = {name: cfg for name, cfg in branches.items() if isinstance(cfg, dict) and cfg.get("status") == "active"}
    owners = list(active.items())
    for i, (left, lcfg) in enumerate(owners):
        for right, rcfg in owners[i + 1 :]:
            for lp in lcfg.get("write", []):
                for rp in rcfg.get("write", []):
                    if isinstance(lp, str) and isinstance(rp, str) and overlaps(lp, rp):
                        failures.append(f"overlapping active ownership: {left}:{lp} vs {right}:{rp}")
    return failures


def main() -> int:
    configure_stdio_utf8()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", default=".", help="git 仓库根目录，默认当前目录")
    parser.add_argument("--registry", default="docs/branch-ownership.json")
    parser.add_argument("--main-branch", default=os.environ.get("GITHUB_BASE_REF") or "main")
    parser.add_argument("--feature-prefix", default="feat/")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    registry_path = repo_root / args.registry
    failures: list[str] = []
    try:
        registry = json.loads(registry_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"branch ownership 检查失败：registry 不可读：{exc}")
        return 1

    failures.extend(validate_registry(registry))
    branches = registry.get("branches", {})
    active = {name: cfg for name, cfg in branches.items() if isinstance(cfg, dict) and cfg.get("status") == "active"}

    try:
        branch = current_branch(repo_root)
    except (subprocess.CalledProcessError, OSError) as exc:
        print(f"branch ownership 检查失败：无法确定当前分支：{exc}")
        return 1

    base_ref = resolve_base_ref(repo_root, args.main_branch)
    if not base_ref:
        print(f"branch ownership 检查失败：无法解析 base ref origin/{args.main_branch} 或 {args.main_branch}")
        return 1

    try:
        changed = run(repo_root, "diff", "--name-only", f"{base_ref}...HEAD").splitlines()
    except (subprocess.CalledProcessError, OSError) as exc:
        print(f"branch ownership 检查失败：无法计算 {base_ref}...HEAD diff：{exc}")
        return 1

    is_feature = branch.startswith(args.feature_prefix)
    if is_feature:
        if branch not in active:
            failures.append(f"{branch}: active feature 分支未登记到 {args.registry}")
        try:
            run(repo_root, "merge-base", "--is-ancestor", base_ref, "HEAD")
        except subprocess.CalledProcessError:
            failures.append(f"{branch}: {base_ref} 不是 HEAD 的 ancestor；请先同步最新 {args.main_branch}")

    own_patterns = active.get(branch, {}).get("write", []) if isinstance(active.get(branch, {}), dict) else []
    exceptions = {
        item.get("path")
        for item in registry.get("exceptions", [])
        if isinstance(item, dict) and item.get("branch") == branch
    }
    other_owned: dict[str, str] = {}
    for name, cfg in active.items():
        if name == branch or not isinstance(cfg, dict):
            continue
        for pattern in cfg.get("write", []):
            if isinstance(pattern, str):
                other_owned[pattern] = name

    for path in [p for p in changed if p]:
        if any(isinstance(pattern, str) and match(path, pattern) for pattern in own_patterns) or path in exceptions:
            continue
        for pattern, owner in other_owned.items():
            if match(path, pattern):
                failures.append(f"{branch}: {path} 属于 {owner}（{pattern}）")
                break
        else:
            if is_feature:
                failures.append(f"{branch}: {path} 不在已登记 feature ownership 内")

    if failures:
        print("branch ownership 检查失败：")
        for failure in failures:
            print(f"- {failure}")
        return 1
    print("branch ownership 检查通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
