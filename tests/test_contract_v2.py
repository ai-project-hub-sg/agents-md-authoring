#!/usr/bin/env python3
"""contract v2 协议一致性工具的机器测试：test-vectors 全量核对 + 真实 artifact 端到端校验。"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = ROOT / "skills" / "agents-md-authoring"
CONTRACT_V2 = SKILL_ROOT / "contract" / "v2"
VECTORS = json.loads((CONTRACT_V2 / "test-vectors.json").read_text(encoding="utf-8"))


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path / f"{name}.py")
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {name}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


evaluate_mod = load_module("evaluate", CONTRACT_V2)
validate_core_mod = load_module("validate_core", CONTRACT_V2)


class HashVectors(unittest.TestCase):
    def test_all(self):
        for vec in VECTORS["hash_vectors"]:
            with self.subTest(id=vec["id"]):
                actual = hashlib.sha256(vec["input_utf8"].encode("utf-8")).hexdigest()
                self.assertEqual(actual, vec["expected_sha256"])


class TriStateVectors(unittest.TestCase):
    def test_all(self):
        predicates = {
            "uses_git": {},
            "public_or_distributed": {},
            "uses_agents_constraints": {},
        }
        for vec in VECTORS["tri_state_vectors"]:
            with self.subTest(id=vec["id"]):
                facts = {
                    k: evaluate_mod.normalize_fact_value(k, v)
                    for k, v in (vec.get("facts") or {}).items()
                    if k in predicates
                }
                if vec.get("expect_error"):
                    with self.assertRaises(evaluate_mod.EvaluationError):
                        evaluate_mod.eval_applies_when(vec["expression"], predicates, facts)
                else:
                    result = evaluate_mod.eval_applies_when(vec["expression"], predicates, facts)
                    self.assertEqual(result, vec["expected"])


class SlugVectors(unittest.TestCase):
    def test_all(self):
        for vec in VECTORS["slug_vectors"]:
            with self.subTest(id=vec["id"]):
                rendered = validate_core_mod.strip_inline_markdown(vec["heading"])
                self.assertEqual(validate_core_mod.github_slug(rendered), vec["expected_slug"])


class NormativityVectors(unittest.TestCase):
    def test_all(self):
        for vec in VECTORS["normativity_vectors"]:
            with self.subTest(id=vec["id"]):
                sections = validate_core_mod.SectionNormativity(vec["markdown"])
                resolved = sections.resolve(vec["anchor"])
                self.assertIsNotNone(resolved, f"anchor {vec['anchor']} 解析不到")
                self.assertEqual(resolved[0], vec["expected_normativity"])


class MappingVectors(unittest.TestCase):
    def test_all(self):
        for vec in VECTORS["mapping_resolution_vectors"]:
            with self.subTest(id=vec["id"]):
                result = evaluate_mod.resolve_mappings(
                    vec["capabilities"], vec["profile_defaults"], vec["project_mappings"]
                )
                self.assertEqual(result, vec["expected"])


class CompletionVectors(unittest.TestCase):
    def test_all(self):
        for vec in VECTORS["completion_vectors"]:
            with self.subTest(id=vec["id"]):
                if "per_dimension_expected" in vec:
                    by_scope: dict[str, list] = {}
                    for row in vec["rows"]:
                        scope = row["key"].split("/", 1)[0]
                        by_scope.setdefault(scope, []).append(row)
                    for scope, expected in vec["per_dimension_expected"].items():
                        result = evaluate_mod.compute_dimension_completion(by_scope[scope])
                        self.assertEqual(result["status"], expected, f"dimension {scope}")
                else:
                    result = evaluate_mod.compute_dimension_completion(vec["rows"])
                    self.assertEqual(result["status"], vec["expected"])


class RealArtifactValidation(unittest.TestCase):
    """真实 artifact 端到端：validate_core 必须通过 core.json 与 profile.json。"""

    def run_validator(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(CONTRACT_V2 / "validate_core.py"), *args],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )

    def test_core_artifact_valid(self):
        result = self.run_validator(
            "--artifact", str(CONTRACT_V2 / "core.json"), "--skill-root", str(SKILL_ROOT)
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_profile_artifact_valid(self):
        result = self.run_validator(
            "--artifact", str(SKILL_ROOT / "profiles" / "git-identity-governance" / "profile.json"),
            "--skill-root", str(SKILL_ROOT),
            "--core", str(CONTRACT_V2 / "core.json"),
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_help_examples_use_active_layout(self):
        result = self.run_validator("--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("contract-draft/v2", result.stdout)
        self.assertNotIn("draft 期", result.stdout)
        self.assertIn("python validate_core.py --artifact core.json", result.stdout)
        self.assertIn("--core core.json", result.stdout)

    def test_frozen_specs_do_not_use_line_number_references(self):
        line_ref = re.compile(r"第\s*\d+\s*行|line\s+\d+", re.IGNORECASE)
        for rel in (
            "references/governance-contract-v2.md",
            "references/profiles/git-identity-governance.md",
        ):
            text = (SKILL_ROOT / rel).read_text(encoding="utf-8")
            self.assertIsNone(line_ref.search(text), f"{rel} 含脆弱行号引用")

    def test_spec_hash_pairing_detects_tampering(self):
        """prose 改动一字节，配对必须失败——hash 证据链的机器验证。"""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            fake_root = tmp_root / "skill"
            spec_rel = Path("references/governance-contract-v2.md")
            target = fake_root / spec_rel
            target.parent.mkdir(parents=True)
            original = (SKILL_ROOT / spec_rel).read_bytes()
            target.write_bytes(original + b"\n")
            result = self.run_validator(
                "--artifact", str(CONTRACT_V2 / "core.json"), "--skill-root", str(fake_root)
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("spec_document.sha256", result.stderr)


class EndToEndEvaluation(unittest.TestCase):
    """真实 core.json + profile.json 的求值端到端。"""

    def run_evaluator(self, input_obj: dict, *extra: str) -> tuple[int, dict | None, str]:
        with tempfile.TemporaryDirectory() as tmp:
            input_path = Path(tmp) / "input.json"
            input_path.write_text(json.dumps(input_obj), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(CONTRACT_V2 / "evaluate.py"),
                 "--core", str(CONTRACT_V2 / "core.json"),
                 "--input", str(input_path),
                 "--supported-major", "2", *extra],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
            )
        if result.returncode == 0:
            return 0, json.loads(result.stdout), ""
        return result.returncode, None, result.stderr

    def test_all_unknown_blocks_everything(self):
        """零输入：所有谓词 unknown、所有 obligation 无行——全部维度 blocked。"""
        code, out, err = self.run_evaluator({"predicates": {}, "obligation_rows": []})
        self.assertEqual(code, 0, err)
        self.assertEqual(out["completion"]["core"]["status"], "blocked")

    def test_full_coverage_complete(self):
        rows = []
        core = json.loads((CONTRACT_V2 / "core.json").read_text(encoding="utf-8"))
        for ob in core["obligations"]:
            rows.append({
                "id": ob["id"], "scope": "core",
                "status": "not_applicable" if ob.get("applies_when") else "covered",
            })
        # conditional 行需要谓词 false 才 not_applicable；改为全部 covered 更直接
        rows = [{"id": ob["id"], "scope": "core", "status": "covered"} for ob in core["obligations"]]
        code, out, err = self.run_evaluator({
            "predicates": {"uses_git": True, "public_or_distributed": True, "uses_agents_constraints": True},
            "obligation_rows": rows,
        })
        self.assertEqual(code, 0, err)
        self.assertEqual(out["completion"]["core"]["status"], "complete")

    def test_unsupported_major_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            input_path = Path(tmp) / "input.json"
            input_path.write_text(json.dumps({"predicates": {}, "obligation_rows": []}), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(CONTRACT_V2 / "evaluate.py"),
                 "--core", str(CONTRACT_V2 / "core.json"),
                 "--input", str(input_path),
                 "--supported-major", "1"],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
            )
        self.assertEqual(result.returncode, 1)
        self.assertIn("MAJOR", result.stderr)

    def test_enabled_profile_requires_artifact(self):
        code, out, err = self.run_evaluator({
            "predicates": {}, "obligation_rows": [], "enabled_profiles": ["git-identity-governance"],
        })
        self.assertEqual(code, 1)
        self.assertIn("未提供 artifact", err)

    def test_profile_dimension_independent(self):
        """core 全 covered + profile 行缺失：core complete，profile blocked（无行即 unknown）。"""
        core = json.loads((CONTRACT_V2 / "core.json").read_text(encoding="utf-8"))
        rows = [{"id": ob["id"], "scope": "core", "status": "covered"} for ob in core["obligations"]]
        code, out, err = self.run_evaluator(
            {
                "predicates": {"uses_git": True, "public_or_distributed": True, "uses_agents_constraints": True},
                "obligation_rows": rows,
                "enabled_profiles": ["git-identity-governance"],
            },
            "--profile", str(SKILL_ROOT / "profiles" / "git-identity-governance" / "profile.json"),
        )
        self.assertEqual(code, 0, err)
        self.assertEqual(out["completion"]["core"]["status"], "complete")
        self.assertEqual(out["completion"]["git-identity-governance"]["status"], "blocked")


class CoverageValidation(unittest.TestCase):
    """validate_coverage：构造合法 coverage 通过，篡改 completion 被捕获。"""

    def build_coverage(self, completion_status: str = "complete") -> dict:
        core = json.loads((CONTRACT_V2 / "core.json").read_text(encoding="utf-8"))
        rows = []
        for ob in core["obligations"]:
            rows.append({
                "id": ob["id"], "scope": "core",
                "applicability": "applicable",
                "status": "covered",
                "evidence": [{"type": "human_review", "value": "x"}],
            })
        return {
            "artifact_type": "agents-md-governance.coverage",
            "schema_version": "2.0.0",
            "generated_at": "2026-12-10T00:00:00Z",
            "protocol": {"major": 2, "selected_by": "explicit_input"},
            "companion": {
                "name": "agents-md-authoring", "status": "available",
                "contract_version": "2.0.0",
                "contract_sha256": hashlib.sha256((CONTRACT_V2 / "core.json").read_bytes()).hexdigest(),
            },
            "profiles": [],
            "mappings": {
                "agent_entry_document": {"value": "AGENTS.md", "source": "core_default"},
                "decision_log": {"value": "docs/DECISIONS.md", "source": "project_custom"},
                "license_file": {"value": ["LICENSE", "COPYING"], "source": "core_default"},
            },
            "predicates": {
                "uses_git": {"value": True, "source": "user"},
                "public_or_distributed": {"value": True, "source": "user"},
                "uses_agents_constraints": {"value": True, "source": "user"},
            },
            "obligations": rows,
            "completion": {
                "core": {"status": completion_status, "blocking_reasons": []},
                "profiles": {},
            },
            "project_specific_extensions": [],
            "extensions": {},
        }

    def run_validator(self, coverage: dict, *extra: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "coverage.json"
            path.write_text(json.dumps(coverage), encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(CONTRACT_V2 / "validate_coverage.py"),
                 "--coverage", str(path), *extra],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
            )

    def test_valid_coverage_passes(self):
        result = self.run_validator(
            self.build_coverage(), "--core", str(CONTRACT_V2 / "core.json")
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_inconsistent_completion_caught(self):
        """申报 complete 但实际有 missing 行——重算比对必须捕获。"""
        coverage = self.build_coverage()
        coverage["obligations"][0]["status"] = "missing"
        result = self.run_validator(coverage, "--core", str(CONTRACT_V2 / "core.json"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("重算", result.stderr)

    def test_waived_without_triple_counts_missing(self):
        coverage = self.build_coverage()
        coverage["obligations"][0]["status"] = "waived"
        coverage["obligations"][0]["waiver"] = {"approved_by": "user"}
        result = self.run_validator(coverage, "--core", str(CONTRACT_V2 / "core.json"))
        self.assertEqual(result.returncode, 1)

    def test_closed_field_rejected(self):
        coverage = self.build_coverage()
        coverage["obligations"][0]["rogue_field"] = True
        result = self.run_validator(coverage)
        self.assertEqual(result.returncode, 1)
        self.assertIn("closed", result.stderr)

    def test_extensions_open(self):
        coverage = self.build_coverage()
        coverage["extensions"] = {"someowner.somekey": {"anything": 1}}
        result = self.run_validator(coverage)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_extensions_bad_key_rejected(self):
        coverage = self.build_coverage()
        coverage["extensions"] = {"nodots": 1}
        result = self.run_validator(coverage)
        self.assertEqual(result.returncode, 1)


if __name__ == "__main__":
    unittest.main()
