"""Score evidence quality without manufacturing scores or runtime results."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import subprocess
import sys
import unittest

SPEC = importlib.util.spec_from_file_location("quality", Path(__file__).resolve().parents[1] / "core/quality.py")
quality = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(quality)


def fixture(root):
    def put(name, value):
        (root / name).write_text(json.dumps(value), encoding="utf-8")
    def ref(name):
        return {"path": name, "sha256": hashlib.sha256((root / name).read_bytes()).hexdigest()}
    (root / "evidence.md").write_text("Synthetic review evidence", encoding="utf-8")
    put("cases.json", {"schemaVersion": "1.0", "cases": [
        {"id": str(i), "kind": kind, "input": "Synthetic request", "expected": ["Observable outcome"],
         "execution": {"status": "not_run", "evidence": []}} for i, kind in enumerate(sorted(quality.CASE_KINDS))]})
    record = {"schemaVersion": "1.0", "policyVersion": "hcm-authoring-quality-0.1", "stage": "pre_prompt",
        "versions": {"requirements": "1", "specification": "2"},
        "reviewer": {"mode": "human", "name": "Synthetic reviewer", "date": "2026-11-21"},
        "change": {"kind": "initial", "before": []}, "subjectEvidence": [ref("evidence.md"), ref("cases.json")],
        "evaluationPlan": "cases.json", "dimensions": {k: {"rating": 4, "rationale": "Synthetic documented assessment",
        "evidence": [ref("evidence.md")]} for k in quality.WEIGHTS}}
    put("quality.json", record)
    put("state.json", {"versions": {"requirements": "1", "specification": "2"},
                       "artifacts": {"quality-review": "quality.json"}})
    return record, put, ref


class QualityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.record, self.put, self.ref = fixture(self.root)

    def result(self):
        self.put("quality.json", self.record)
        return quality.assess_quality(self.root)

    def test_weighted_full_score_is_not_runtime_pass(self):
        result = self.result()
        self.assertEqual(result["score"], 100)
        self.assertEqual(result["band"], "REVIEW_CANDIDATE")
        self.assertEqual(result["evaluationExecution"], "NOT_RUN")

    def test_unassessed_not_zero_or_rejected(self):
        self.record["dimensions"]["business_design"]["rating"] = None
        r = self.result()
        self.assertIsNone(r["score"])
        self.assertIsNone(r["band"])
        self.assertEqual(r["assessmentState"], "UNASSESSED")
        self.assertFalse(r["reviewEligible"])

    def test_weighting_is_hcm_specific(self):
        self.record["dimensions"]["business_design"]["rating"] = 0
        self.assertEqual(self.result()["score"], 75)
        self.assertEqual(self.result()["band"], "NEEDS_REVISION")

    def test_band_boundaries(self):
        self.assertEqual(quality.band(85), "REVIEW_CANDIDATE")
        self.assertEqual(quality.band(84.99), "NEEDS_REVISION")
        self.assertEqual(quality.band(65), "NEEDS_REVISION")
        self.assertEqual(quality.band(64.99), "MAJOR_REWORK")

    def test_stale_evidence_blocks_even_high_ratings(self):
        (self.root / "evidence.md").write_text("Changed after review", encoding="utf-8")
        self.assertFalse(self.result()["reviewEligible"])

    def test_stale_versions_block(self):
        self.record["versions"]["specification"] = "old"
        self.assertFalse(self.result()["reviewEligible"])

    def test_unattributed_ratings_block(self):
        self.record["reviewer"] = {"mode": "unassigned"}
        self.assertFalse(self.result()["reviewEligible"])

    def test_boolean_is_not_a_rating(self):
        self.record["dimensions"]["business_design"]["rating"] = True
        self.assertFalse(self.result()["reviewEligible"])

    def test_missing_case_category_blocks(self):
        data = json.loads((self.root / "cases.json").read_text())
        data["cases"].pop()
        self.put("cases.json", data)
        self.record["subjectEvidence"][1] = self.ref("cases.json")
        self.assertFalse(self.result()["reviewEligible"])

    def test_pass_without_execution_evidence_is_not_accepted(self):
        data = json.loads((self.root / "cases.json").read_text())
        data["cases"][0]["execution"]["status"] = "pass"
        self.put("cases.json", data)
        self.record["subjectEvidence"][1] = self.ref("cases.json")
        self.assertFalse(self.result()["reviewEligible"])

    def test_blocked_is_not_failure_or_pass(self):
        data = json.loads((self.root / "cases.json").read_text())
        data["cases"][0]["execution"] = {"status": "blocked", "evidence": [self.ref("evidence.md")]}
        self.put("cases.json", data)
        self.record["subjectEvidence"][1] = self.ref("cases.json")
        result = self.result()
        self.assertEqual(result["evaluationExecution"], "BLOCKED")
        self.assertFalse(result["reviewEligible"])
        self.assertEqual(result["score"], 100)

    def test_enhancement_requires_before_review(self):
        self.record["change"] = {"kind": "enhancement", "before": []}
        self.assertFalse(self.result()["reviewEligible"])

    def test_complete_before_after_review(self):
        self.put("before.json", self.result())
        self.record["change"] = {"kind": "enhancement", "before": [self.ref("before.json")]}
        self.assertTrue(self.result()["reviewEligible"])

    def test_evidence_cannot_escape_workspace(self):
        self.record["subjectEvidence"][0]["path"] = "../outside.md"
        self.assertFalse(self.result()["reviewEligible"])

    def test_snapshot_is_preserved_and_not_overwritten(self):
        script = Path(quality.__file__)
        args = [sys.executable, str(script), "--workspace", str(self.root), "--snapshot", "quality-history/before.json"]
        first = subprocess.run(args, capture_output=True)
        self.assertEqual(first.returncode, 0)
        path = self.root / "quality-history/before.json"
        contents = path.read_bytes()
        self.assertEqual(json.loads(contents)["score"], 100)
        self.assertNotEqual(subprocess.run(args, capture_output=True).returncode, 0)
        self.assertEqual(path.read_bytes(), contents)

    def test_snapshot_cannot_escape_history_directory(self):
        result = subprocess.run([sys.executable, str(Path(quality.__file__)), "--workspace", str(self.root),
                                 "--snapshot", "outside.json"], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.root / "outside.json").exists())


if __name__ == "__main__":
    unittest.main()
