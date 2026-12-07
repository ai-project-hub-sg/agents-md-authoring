#!/usr/bin/env python3
"""把核心模板实例化到临时项目骨架，并验证模板内本地链接。"""
from __future__ import annotations

import argparse
import shutil
import sys
import tempfile
from pathlib import Path
from _console_output import configure_stdio_utf8

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from check_markdown_links import scan  # noqa: E402

TEMPLATE_MAP = {
    "AGENTS.template.md": "AGENTS.md",
    "PROJECT_STATUS.template.md": "docs/PROJECT_STATUS.md",
    "DECISIONS.template.md": "docs/DECISIONS.md",
    "CR.template.md": "docs/changes/CR-0001.md",
    "GIT_GOVERNANCE.template.md": "docs/GIT_GOVERNANCE.md",
    "COMMIT_MESSAGES.template.md": "docs/COMMIT_MESSAGES.md",
    "BRANCHING.template.md": "docs/BRANCHING.md",
    "REVIEW_GUIDE.template.md": "docs/REVIEW_GUIDE.md",
    "VERSIONING.template.md": "docs/VERSIONING.md",
    "agent-rules.domain.template.md": "docs/agent-rules/domain.md",
}


def main() -> int:
    configure_stdio_utf8()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets", default=str(SCRIPT_DIR.parent / "assets"))
    args = parser.parse_args()
    assets = Path(args.assets).resolve()
    missing = [name for name in TEMPLATE_MAP if not (assets / name).exists()]
    if missing:
        print("缺少模板文件：" + ", ".join(missing), file=sys.stderr)
        return 2

    with tempfile.TemporaryDirectory(prefix="agents-md-template-") as tmp:
        root = Path(tmp)
        for source_name, target_name in TEMPLATE_MAP.items():
            target = root / target_name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(assets / source_name, target)
        # AGENTS 模板引用的是目标项目完整文档骨架。这里只验证链接路径形态，
        # 因此为核心/条件文档创建占位文件；是否适用仍由实际项目裁剪决定。
        for name in [
            "docs/PRD.md",
            "docs/PROJECT_DISCOVERY.md",
            "docs/ARCHITECTURE.md",
            "docs/DEVELOPMENT.md",
            "docs/TEST_PLAN.md",
            "docs/CI_CD.md",
            "docs/THREAT_MODEL.md",
        ]:
            target = root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("# placeholder" + chr(10), encoding="utf-8")
        errors = scan(root)
    if errors:
        print("模板实例化后的本地链接检查失败：")
        print("\n".join(errors))
        return 1
    print("模板实例化后的本地链接检查通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
