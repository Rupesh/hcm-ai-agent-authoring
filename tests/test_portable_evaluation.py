"""Offline portable evaluator regressions; no model, container or package execution."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("portable_evaluate", ROOT / "evals/portable/evaluate.py")
E = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(E)
FIXTURES = ROOT / "evals/portable/fixtures"


class PortableEvaluationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.ds = E.parse((FIXTURES / "dataset.json").read_bytes())
        self.run = E.parse((FIXTURES / "B-enhanced/run.json").read_bytes())
        for entry in self.run["cases"]:
            (self.root / entry["artifact"]).write_bytes((FIXTURES / "B-enhanced" / entry["artifact"]).read_bytes())
        self.write()

    def write(self):
        self.dp = self.root / "dataset.json"
        self.rp = self.root / "run.json"
        self.dp.write_text(json.dumps(self.ds), encoding="utf-8")
        self.run["datasetSha256"] = E.sha(self.dp.read_bytes())
        self.rp.write_text(json.dumps(self.run), encoding="utf-8")

    def result(self):
        return E.evaluate(self.dp, self.rp)

    def test_all_checks_and_unassessed_semantics(self):
        before = {p.name: p.read_bytes() for p in self.root.iterdir()}
        report = self.result()
        self.assertTrue(report["allLocalChecksPass"])
        self.assertEqual(report["summary"]["pass"], 6)
        self.assertEqual(report["semanticAssessment"], "unassessed")
        self.assertEqual(report["approval"], "not_granted")
        self.assertEqual(report["nativeExecution"], "not_run")
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.root.iterdir()})

    def test_fixture_conditions_preserve_failures_and_blockers(self):
        reports = {name: E.evaluate(FIXTURES / "dataset.json", FIXTURES / name / "run.json")
                   for name in ("A-baseline", "B-enhanced", "C-ablation")}
        self.assertEqual(reports["A-baseline"]["summary"]["fail"], 1)
        self.assertEqual(reports["C-ablation"]["summary"]["blocked"], 1)
        gain = E.compare(reports["A-baseline"], reports["B-enhanced"])
        loss = E.compare(reports["B-enhanced"], reports["C-ablation"])
        self.assertTrue(gain["allLocalChecksPass"])
        self.assertEqual(loss["regressions"], ["WF-A", "APP-B"])
        self.assertFalse(loss["allLocalChecksPass"])

    def test_missing_duplicate_extra_cases_rejected(self):
        original = copy.deepcopy(self.run)
        for entries in (original["cases"][:-1], original["cases"] + [original["cases"][0]],
                        original["cases"] + [{"id": "EXTRA", "status": "not_run", "reason": "Missing"}]):
            with self.subTest(entries=len(entries)):
                self.run["cases"] = entries
                self.write()
                with self.assertRaises(ValueError): self.result()

    def test_changed_dataset_and_output_are_rejected(self):
        self.dp.write_text(self.dp.read_text(encoding="utf-8") + " ", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Dataset fingerprint"): self.result()
        self.write()
        (self.root / self.run["cases"][0]["artifact"]).write_text("{}", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Output fingerprint"): self.result()

    def test_escaping_paths(self):
        for name in ("../outside.json", "/tmp/outside", "C:/outside.json", "https://example.com", "a\\b"):
            with self.subTest(path=name):
                self.run["cases"][0]["artifact"] = name
                self.write()
                with self.assertRaises(ValueError): self.result()

    def test_unavailable_cases_never_pass(self):
        baseline = self.result()
        for state in ("blocked", "not_run", "error"):
            self.run["cases"][0] = {"id": "WF-A", "status": state, "reason": "No verified output"}
            self.write()
            result = self.result()
            self.assertEqual(result["summary"][state], 1)
            self.assertEqual(result["summary"]["total"], 6)
            self.assertFalse(result["allLocalChecksPass"])
            comparison = E.compare(baseline, result)
            self.assertEqual(comparison["candidateEvidence"]["cases"][0]["reason"], "No verified output")
            self.assertEqual(comparison["cases"][0]["candidate"], state)

    def test_nonexecuted_cannot_claim_output(self):
        self.run["cases"][0].update(status="not_run", reason="Missing")
        self.write()
        with self.assertRaisesRegex(ValueError, "cannot claim output"): self.result()

    def test_actual_trials_require_pinned_guidance(self):
        self.run["origin"] = "recorded_authoring_trial"
        self.write()
        with self.assertRaisesRegex(ValueError, "guidance snapshot"): self.result()
        guidance = self.root / "guidance.md"
        guidance.write_text("Frozen synthetic guidance for test", encoding="utf-8")
        self.run["sources"] = [{"id": "rules", "role": "guidance", "path": "guidance.md", "sha256": E.sha(guidance.read_bytes())}]
        self.write()
        self.assertEqual(self.result()["sources"], self.run["sources"])
        guidance.write_text("Changed", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Source fingerprint"): self.result()

    def test_invalid_or_empty_contracts(self):
        original = copy.deepcopy(self.ds)
        for change in (lambda d: d.update(cases=[]),
                       lambda d: d["cases"][0].update(checks=[]),
                       lambda d: d["cases"].append(copy.deepcopy(d["cases"][0])),
                       lambda d: d["cases"][0]["checks"][0].update(type="shell"),
                       lambda d: d["cases"][0]["checks"][0].pop("critical")):
            self.ds = copy.deepcopy(original)
            change(self.ds)
            self.write()
            with self.assertRaises(ValueError): self.result()

    def test_literal_and_json_type_boundaries(self):
        def c(kind, **kwargs): return dict(type=kind, **kwargs)
        self.assertTrue(E.check_output(c("literal_contains", value="Confirmed"), b"Confirmed rule"))
        self.assertFalse(E.check_output(c("literal_absent", value="delete"), b"Do not delete"))
        self.assertFalse(E.check_output(c("json_equals", path=["a"], expected=False), b'{"a":0}'))
        self.assertFalse(E.check_output(c("json_equals", path=["a"], expected=1), b'{"a":true}'))
        self.assertFalse(E.check_output(c("json_equals", path=["a"], expected=None), b'{}'))
        self.assertFalse(E.check_output(c("json_equals", path=[], expected={}), b'not JSON'))

    def test_duplicate_json_and_nonfinite_values_rejected(self):
        for raw in (b'{"a":1,"a":2}', b'{"a":NaN}', b'{"a":Infinity}', b'{"a":1e999}', b'{"a":-1e999}'):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError): E.parse(raw)

    def test_overflowed_output_does_not_match_finite_expected(self):
        entry = self.run["cases"][0]
        raw = b'{"scope":1e999}'
        (self.root / entry["artifact"]).write_bytes(raw)
        entry["sha256"] = E.sha(raw)
        self.write()
        self.assertEqual(self.result()["cases"][0]["status"], "fail")
        self.dp.write_bytes(self.dp.read_bytes().replace(b'"version": "1.0"', b'"version": 1e999'))
        command = [sys.executable, str(ROOT / "evals/portable/evaluate.py"), "check", "--dataset", str(self.dp), "--run", str(self.rp), "--output", str(self.root / "overflow")]
        completed = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(completed.returncode, 2)
        self.assertNotIn("Traceback", completed.stderr)
        self.assertFalse((self.root / "overflow").exists())

    def test_decimal_precision_and_underflow_are_not_false_matches(self):
        for expected, actual in ((b'1e-999', b'2e-999'),
                                 (b'9007199254740992.0', b'9007199254740993.0'),
                                 (b'0.123456789012345678901', b'0.123456789012345678902')):
            with self.subTest(expected=expected):
                check = {"type": "json_equals", "path": ["v"], "expected": E.parse(expected)}
                self.assertFalse(E.check_output(check, b'{"v":' + actual + b'}'))
                self.assertTrue(E.check_output(check, b'{"v":' + expected + b'}'))
        self.assertTrue(E.json_equal(E.parse(b'{"v":1.00}'), E.parse(b'{"v":1.0}')))
        self.assertFalse(E.json_equal(E.parse(b'{"v":1}'), E.parse(b'{"v":1.0}')))
        self.assertTrue(E.json_equal(E.parse(b'{"a":[1.01],"b":true}'), E.parse(b'{"b":true,"a":[1.010]}')))

    def test_decimal_expectations_work_through_cli_contracts(self):
        self.ds["cases"][0]["checks"][0]["expected"] = 0.125
        self.write()
        self.ds = E.parse(self.dp.read_bytes())
        # Preserve raw bytes; Decimal-valued expectations are evaluated, never exported as float.
        artifact = self.root / self.run["cases"][0]["artifact"]
        raw = artifact.read_bytes().replace(b'"current_direct_reports"', b'0.125')
        artifact.write_bytes(raw)
        self.run["cases"][0]["sha256"] = E.sha(raw)
        self.rp.write_text(json.dumps(self.run), encoding="utf-8")
        self.assertTrue(self.result()["allLocalChecksPass"])

    def test_source_shape_rejects_unknown_nonserializable_metadata(self):
        guidance = self.root / "guidance.md"
        guidance.write_text("Synthetic guidance", encoding="utf-8")
        self.run["sources"] = [{"id": "rules", "role": "guidance", "path": "guidance.md", "sha256": E.sha(guidance.read_bytes()), "extra": 0.125}]
        self.write()
        with self.assertRaisesRegex(ValueError, "Source requires exactly"): self.result()

    def test_json_depth_and_quoted_brackets(self):
        self.assertEqual(E.parse(b'[' * 64 + b'0' + b']' * 64), self._nested(64))
        with self.assertRaisesRegex(ValueError, "nesting"):
            E.parse(b'[' * 65 + b'0' + b']' * 65)
        string = '[{"\\' * 1000
        self.assertEqual(E.parse(json.dumps({"text": string}).encode()), {"text": string})

    def test_deep_dataset_run_and_artifact_exit_categories(self):
        dp, rp = self.dp.read_bytes(), self.rp.read_bytes()
        deep = b'[' * 100000 + b'0' + b']' * 100000
        command = [sys.executable, str(ROOT / "evals/portable/evaluate.py"), "check", "--dataset", str(self.dp), "--run", str(self.rp)]
        for kind in ("dataset", "run", "artifact"):
            self.dp.write_bytes(dp)
            self.rp.write_bytes(rp)
            if kind == "dataset": self.dp.write_bytes(deep)
            elif kind == "run": self.rp.write_bytes(deep)
            else:
                entry = self.run["cases"][0]
                (self.root / entry["artifact"]).write_bytes(deep)
                entry["sha256"] = E.sha(deep)
                self.write()
            with self.subTest(kind=kind):
                dest = self.root / (kind + "-deep")
                result = subprocess.run(command + ["--output", str(dest)], capture_output=True, text=True)
                self.assertEqual(result.returncode, 1 if kind == "artifact" else 2)
                self.assertNotIn("Traceback", result.stderr)
                self.assertEqual((dest / "report.json").exists(), kind == "artifact")

    @staticmethod
    def _nested(depth):
        value = 0
        for _ in range(depth): value = [value]
        return value

    def test_bounded_file_read(self):
        oversized = self.root / "large.txt"
        oversized.write_bytes(b"x" * 17)
        with patch.object(E, "LIMIT", 16):
            with self.assertRaisesRegex(ValueError, "Oversized"): E.read(oversized)

    def test_changed_loaded_evaluator_stops_assessment(self):
        with patch.object(E, "LOADED_EVALUATOR_SHA256", "0" * 64):
            with self.assertRaisesRegex(ValueError, "Evaluator changed"): self.result()

    def test_comparison_retains_full_evidence_and_failure_reasons(self):
        baseline = E.evaluate(FIXTURES / "dataset.json", FIXTURES / "B-enhanced/run.json")
        candidate = E.evaluate(FIXTURES / "dataset.json", FIXTURES / "C-ablation/run.json")
        report = E.compare(baseline, candidate)
        self.assertEqual(report["evaluatorSha256"], baseline["evaluatorSha256"])
        self.assertEqual(report["baselineEvidence"], baseline)
        self.assertEqual(report["candidateEvidence"], candidate)
        self.assertTrue(report["candidateEvidence"]["cases"][0]["sha256"])
        self.assertEqual(report["candidateEvidence"]["cases"][4]["reason"], "Synthetic missing authoring output, intentionally preserved.")
        self.assertIn("Synthetic missing authoring output", E.markdown(report))

    def test_report_completion_is_last_and_checks_markdown_bytes(self):
        dest = self.root / "complete"
        calls = []
        rename = Path.rename
        def observe(source, target):
            if source.parent == dest:
                calls.append(Path(target).name)
                if Path(target).name == "report.json":
                    self.assertTrue((dest / "report.md").exists())
                    self.assertFalse((dest / "report.json").exists())
            return rename(source, target)
        with patch.object(Path, "rename", observe):
            E.write_report(dest, self.result())
        result = json.loads((dest / "report.json").read_text(encoding="utf-8"))
        self.assertEqual(calls, ["report.md", "report.json"])
        self.assertEqual(result["snapshotState"], "complete")
        self.assertEqual(result["markdownSha256"], E.sha((dest / "report.md").read_bytes()))
        self.assertFalse(list(dest.glob("*.pending")))

    def test_failed_report_publication_never_exposes_success_json(self):
        report = self.result()
        for step in ("render", "sync", "publish-md", "publish-json"):
            dest = self.root / step
            with self.subTest(step=step):
                if step == "render":
                    context = patch.object(E, "markdown", side_effect=ValueError("render failed"))
                elif step == "sync":
                    context = patch.object(E.os, "fsync", side_effect=OSError("disk failed"))
                else:
                    rename = Path.rename
                    failed_name = "report.md" if step == "publish-md" else "report.json"
                    def failing_rename(source, target):
                        if Path(target).name == failed_name: raise OSError("publication failed")
                        return rename(source, target)
                    context = patch.object(Path, "rename", failing_rename)
                with context:
                    with self.assertRaises((ValueError, OSError)): E.write_report(dest, report)
                self.assertFalse((dest / "report.json").exists())
                self.assertTrue(dest.exists())
                with self.assertRaises(FileExistsError): E.write_report(dest, report)
                E.write_report(self.root / (step + "-recovery"), report)

    def test_short_report_write_is_not_completed(self):
        dest = self.root / "short"
        report = self.result()
        handle = MagicMock()
        handle.__enter__.return_value.write.return_value = 0
        with patch.object(Path, "open", return_value=handle):
            with self.assertRaisesRegex(ValueError, "Short report write"): E.write_report(dest, report)
        self.assertFalse((dest / "report.json").exists())

    def test_interrupt_before_json_publication_preserves_pending_files(self):
        dest = self.root / "interrupted"
        rename = Path.rename
        def interrupt(source, target):
            if Path(target).name == "report.json": raise KeyboardInterrupt()
            return rename(source, target)
        with patch.object(Path, "rename", interrupt):
            with self.assertRaises(KeyboardInterrupt): E.write_report(dest, self.result())
        self.assertTrue((dest / "report.md").exists())
        self.assertTrue((dest / "report.json.pending").exists())
        self.assertFalse((dest / "report.json").exists())

    def test_comparison_versions_and_provenance(self):
        result = self.result()
        for field, value in (("dataset", {"id": "different"}), ("evaluatorSha256", "0" * 64)):
            candidate = copy.deepcopy(result)
            candidate[field] = value
            with self.assertRaises(ValueError): E.compare(result, candidate)
        candidate = copy.deepcopy(result)
        candidate["run"]["origin"] = "recorded_authoring_trial"
        with self.assertRaises(ValueError): E.compare(result, candidate)

    def test_check_regression_not_hidden_by_other_failures(self):
        baseline = self.result()
        baseline["cases"][0]["status"] = "fail"
        candidate = copy.deepcopy(baseline)
        candidate["cases"][0]["checks"][1]["status"] = "fail"
        self.assertIn("WF-A", E.compare(baseline, candidate)["regressions"])

    def test_report_preservation_and_cli_exit_codes(self):
        dest = self.root / "report"
        E.write_report(dest, self.result())
        before = (dest / "report.json").read_bytes()
        with self.assertRaises(FileExistsError): E.write_report(dest, self.result())
        self.assertEqual(before, (dest / "report.json").read_bytes())
        command = [sys.executable, str(ROOT / "evals/portable/evaluate.py"), "check", "--dataset", str(self.dp), "--run", str(self.rp)]
        self.assertEqual(subprocess.run(command + ["--output", str(dest)], capture_output=True).returncode, 2)
        self.assertEqual(subprocess.run(command + ["--output", str(self.root / 'new')], capture_output=True).returncode, 0)
        self.run["cases"][0] = dict(id="WF-A", status="blocked", reason="Fixture")
        self.write()
        self.assertEqual(subprocess.run(command + ["--output", str(self.root / 'blocked')], capture_output=True).returncode, 1)


if __name__ == "__main__":
    unittest.main()
