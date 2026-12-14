"""Synthetic packet/comparator plumbing only; no blind semantic evaluation is claimed."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def module(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


P = module("semantic_packets", "evals/semantic/prepare.py")
V = module("semantic_record_comparator", "evals/semantic/verify.py")
FIXTURE = ROOT / "evals/semantic/fixtures/cases.json"


class SemanticPacketTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.reviewer, self.custodian = self.root / "reviewer", self.root / "custodian"
        self.data = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def prepare(self, source=FIXTURE):
        result = P.prepare(source, self.reviewer, self.custodian)
        self.manifest = json.loads((self.reviewer / "manifest.json").read_text(encoding="utf-8"))
        self.contract = json.loads((self.custodian / "contract.json").read_text(encoding="utf-8"))
        self.key = json.loads((self.custodian / "key.json").read_text(encoding="utf-8"))
        return result

    def hypothetical_review(self):
        # Deliberately oracle-derived, to test record mechanics, never semantic accuracy.
        cases = []
        for rid, expected in self.contract["cases"].items():
            quote = (self.custodian / expected["candidate"]).read_text(encoding="utf-8").strip()
            source = (self.custodian / expected["source"]).read_text(encoding="utf-8").strip()
            item = {"id": rid, "status": expected["status"], "features": [], "findings": [], "evidence": []}
            citation = {"quote": quote, "sourceQuote": source, "reason": "Hypothetical component fixture with visible expectations."}
            if expected["requiredCriteria"]:
                item["findings"] = [{**citation, "criterion": c} for c in expected["requiredCriteria"]]
            else:
                item["evidence"] = [citation]
            cases.append(item)
        pairs = [{**p, "reason": "Oracle-derived plumbing check only.", "quotes": [
            (self.custodian / self.contract["cases"][rid]["candidate"]).read_text(encoding="utf-8").strip()
            for rid in (p["left"], p["right"])]} for p in self.contract["pairs"]]
        return {"reviewer": "hypothetical-component-reviewer", "reviewerManifestSha256": self.contract["reviewerManifestSha256"], "cases": cases, "pairs": pairs}

    def test_registry_and_unassessed_case_coverage(self):
        registry = json.loads((ROOT / "evals/datasets.json").read_text(encoding="utf-8"))
        self.assertEqual(len({d["id"] for d in registry["datasets"]}), len(registry["datasets"]))
        for entry in registry["datasets"]:
            dataset = json.loads((ROOT / "evals" / entry["path"]).read_text(encoding="utf-8"))
            self.assertEqual((entry["id"], entry["version"]), (dataset["id"], dataset["version"]))
            self.assertEqual(entry["ownerRole"], "solution_designer")
        P.validate(self.data)
        self.assertEqual(len(self.data["cases"]), 12)
        self.assertEqual(len(self.data["pairs"]), 3)
        self.assertEqual(self.data["executionStatus"], "not_run")
        self.assertEqual(self.data["oracleStatus"], "authored_not_independently_calibrated")
        statuses = [c["expected"]["status"] for c in self.data["cases"]]
        self.assertEqual((statuses.count("ready"), statuses.count("rewrite"), statuses.count("clarification")), (4, 7, 1))
        criteria = {x for c in self.data["cases"] for x in c["expected"]["requiredCriteria"]}
        self.assertEqual(criteria, set(self.data["criteria"]))
        self.assertEqual(self.data["version"], "1.1")
        for case in self.data["cases"]:
            self.assertEqual(set(case["assessment"]), set(self.data["criteria"]))
        app = next(x for x in self.data["cases"] if x["id"] == "S09")
        self.assertFalse(app["assessment"]["C-BUDGET"]["applicable"])
        for cid in ("S05", "S06"):
            self.assertTrue(next(x for x in self.data["cases"] if x["id"] == cid)["assessment"]["C-BUDGET"]["applicable"])

    def test_packet_has_no_oracle_original_ids_or_condition_mapping(self):
        result = self.prepare()
        self.assertEqual(result["status"], "prepared_not_reviewed")
        self.assertEqual(result["cases"], 12)
        self.assertEqual({p.name for p in self.reviewer.glob("*.json")}, {"manifest.json", "review-template.json"})
        self.assertNotIn("mapping", self.manifest)
        self.assertNotIn("expected", self.manifest)
        self.assertNotIn("authors", self.manifest)
        for case in self.manifest["cases"]:
            self.assertRegex(case["id"], r"^R\d{3}$")
            self.assertNotIn("expected", case)
        reviewer_bytes = b"\n".join(p.read_bytes() for p in self.reviewer.rglob("*") if p.is_file())
        for case in self.data["cases"]:
            self.assertNotIn(case["expected"]["rationale"].encode(), reviewer_bytes)
            self.assertNotIn(('"' + case["id"] + '"').encode(), reviewer_bytes)
        self.assertEqual(self.contract["reviewerManifestSha256"], P.io.sha((self.reviewer / "manifest.json").read_bytes()))

    def test_snapshot_bytes_and_mapping_match_authoritative_dataset(self):
        before = FIXTURE.read_bytes()
        self.prepare()
        self.assertEqual((self.custodian / "dataset.json").read_bytes(), before)
        self.assertEqual(FIXTURE.read_bytes(), before)
        self.assertEqual(set(self.key["mapping"]), {c["id"] for c in self.data["cases"]})
        for case in self.data["cases"]:
            rid = self.key["mapping"][case["id"]]
            for field in ("source", "candidate"):
                raw = (self.reviewer / rid / (field + ".md")).read_bytes()
                self.assertEqual(raw, (case[field] + "\n").encode())
                self.assertEqual(raw, (self.custodian / "packet" / rid / (field + ".md")).read_bytes())
                self.assertEqual(P.io.sha(raw), self.contract["cases"][rid][field + "Sha256"])

    def test_random_order_is_applied_to_both_packet_and_key(self):
        with patch.object(P.random.SystemRandom, "shuffle", lambda _, items: items.reverse()):
            self.prepare()
        self.assertEqual(self.key["mapping"]["S12"], "R001")
        self.assertEqual(self.manifest["cases"][0]["id"], "R001")

    def test_hypothetical_records_check_but_do_not_create_semantic_result(self):
        self.prepare()
        result = V.assess(self.custodian, self.hypothetical_review(), self.reviewer)
        self.assertEqual(result["status"], "pass")
        self.assertEqual((result["cases"], result["pairs"]), (12, 3))
        self.assertEqual(self.contract["executionStatus"], "not_run")
        self.assertEqual(self.manifest["status"], "prepared_not_reviewed")

    def test_missed_defect_and_false_rejection_are_comparison_failures(self):
        self.prepare()
        for original in ("S03", "S01"):
            review = self.hypothetical_review()
            rid = self.key["mapping"][original]
            row = next(x for x in review["cases"] if x["id"] == rid)
            row["status"] = "ready" if original == "S03" else "rewrite"
            self.assertEqual(V.assess(self.custodian, review, self.reviewer)["status"], "fail")

    def test_unexpected_findings_need_adjudication_even_with_correct_verdict(self):
        self.prepare()
        for original, criterion in (("S03", "C-CONFIRM"), ("S09", "C-BUDGET"), ("S11", "UNKNOWN")):
            review = self.hypothetical_review()
            rid = self.key["mapping"][original]
            row = next(x for x in review["cases"] if x["id"] == rid)
            citation = copy.deepcopy((row["findings"] or row["evidence"])[0])
            row["findings"].append({**citation, "criterion": criterion})
            result = V.assess(self.custodian, review, self.reviewer)
            self.assertEqual(result["status"], "fail")
            self.assertTrue(any(f["field"] == "unexpected_finding_requires_adjudication" for f in result["failures"]))
            self.assertEqual(result["semanticAccuracy"], "not_established")

    def test_allowed_overlap_does_not_penalize_valid_diagnosis(self):
        self.prepare()
        review = self.hypothetical_review()
        for original in ("S02", "S12"):
            row = next(x for x in review["cases"] if x["id"] == self.key["mapping"][original])
            row["findings"].append({**row["findings"][0], "criterion": "C-SCOPE"})
        self.assertEqual(V.assess(self.custodian, review, self.reviewer)["status"], "pass")

    def test_labelled_pair_quotes_preserve_judgments_and_original_bytes(self):
        self.prepare()
        for label_field in ("id", "case"):
            review = self.hypothetical_review()
            for pair in review["pairs"]:
                pair["quotes"] = [{label_field: pair[side], "quote": quote}
                                  for side, quote in zip(("left", "right"), pair["quotes"])]
            before = copy.deepcopy(review)
            normalized, changes = V.normalize_pair_quotes(review)
            self.assertEqual(review, before)
            self.assertEqual(normalized["cases"], review["cases"])
            self.assertEqual(len(changes), 6)
            for old, new in zip(review["pairs"], normalized["pairs"]):
                self.assertEqual({k: v for k, v in old.items() if k != "quotes"}, {k: v for k, v in new.items() if k != "quotes"})
                self.assertEqual([q["quote"] for q in old["quotes"]], new["quotes"])
            result = V.assess(self.custodian, review, self.reviewer)
            self.assertEqual(result["status"], "pass")
            self.assertFalse(result["evidenceNormalization"]["semanticFieldsChanged"])
            self.assertEqual(len(result["evidenceNormalization"]["pairQuoteConversions"]), 6)

    def test_pair_quote_labels_shapes_and_literal_evidence_fail_closed(self):
        self.prepare()
        original = self.hypothetical_review()
        for malformed in ({"id": "OTHER", "quote": "text"}, {"id": "R001", "quote": "text", "extra": "discard me"},
                          {"quote": "text"}, {"case": "R001", "quote": {}}, 42):
            review = copy.deepcopy(original)
            review["pairs"][0]["quotes"][0] = malformed
            with self.subTest(malformed=malformed):
                with self.assertRaises(ValueError): V.assess(self.custodian, review, self.reviewer)
        review = copy.deepcopy(original)
        pair = review["pairs"][0]
        pair["quotes"][0] = {"id": pair["left"], "quote": "This quotation was invented and is absent from the candidate."}
        with self.assertRaisesRegex(ValueError, "Pair quote does not occur"): V.assess(self.custodian, review, self.reviewer)

    def test_actual_received_stage_or_bytes_change_blocks_comparison(self):
        self.prepare()
        review = self.hypothetical_review()
        manifest_path = self.reviewer / "manifest.json"
        original = manifest_path.read_bytes()
        value = json.loads(original)
        value["cases"][0]["stage"] = "next_response"
        manifest_path.write_text(json.dumps(value), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "manifest differs"): V.assess(self.custodian, review, self.reviewer)
        manifest_path.write_bytes(original)
        row = self.manifest["cases"][0]
        (self.reviewer / row["candidate"]).write_text("Changed received content", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Received source/candidate changed"): V.assess(self.custodian, review, self.reviewer)

    def test_dataset_key_or_seal_tampering_and_missing_bindings_block(self):
        self.prepare()
        review = self.hypothetical_review()
        for name in ("dataset.json", "key.json", "preparation.json", "reviewer-manifest.json", "registry.json"):
            path = self.custodian / name
            raw = path.read_bytes()
            path.write_text("{}", encoding="utf-8")
            with self.subTest(name=name):
                with self.assertRaises(ValueError): V.assess(self.custodian, review, self.reviewer)
            path.write_bytes(raw)
        review.pop("reviewerManifestSha256")
        with self.assertRaisesRegex(ValueError, "manifest differs"): V.assess(self.custodian, review, self.reviewer)

    def test_contract_stage_or_expected_findings_cannot_be_rehashed_into_validity(self):
        self.prepare()
        review = self.hypothetical_review()
        path = self.custodian / "contract.json"
        value = json.loads(path.read_text(encoding="utf-8"))
        value["cases"][self.key["mapping"]["S06"]]["stage"] = "instruction"
        path.write_text(json.dumps(value), encoding="utf-8")
        seal_path = self.custodian / "preparation.json"
        seal = json.loads(seal_path.read_text(encoding="utf-8"))
        seal["contractSha256"] = P.io.sha(path.read_bytes())
        seal_path.write_text(json.dumps(seal), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "contract/bindings mismatch"): V.assess(self.custodian, review, self.reviewer)

    def test_unregistered_version_hash_or_role_drift_stops_preparation(self):
        copy_path = self.root / "copy.json"
        copy_path.write_bytes(FIXTURE.read_bytes())
        for field, value in (("version", "9.0"), ("author", "other-curator")):
            changed = copy.deepcopy(self.data)
            changed[field] = value
            copy_path.write_text(json.dumps(changed), encoding="utf-8")
            with self.assertRaises(ValueError): P.prepare(copy_path, self.reviewer, self.custodian)
            self.assertFalse(self.reviewer.exists())
        registry = json.loads(P.REGISTRY_PATH.read_text(encoding="utf-8"))
        registry["datasets"][1]["ownerRole"] = "ordinary_user"
        with self.assertRaisesRegex(ValueError, "role/classification"):
            P.registered(self.data, FIXTURE.read_bytes(), registry)

    def test_registry_byte_copy_is_accepted_without_new_authority(self):
        copy_path = self.root / "copy.json"
        copy_path.write_bytes(FIXTURE.read_bytes())
        self.prepare(copy_path)
        self.assertEqual(self.contract["registrySha256"], P.io.sha(P.REGISTRY_PATH.read_bytes()))
        self.assertEqual(self.contract["oracleStatus"], "authored_not_independently_calibrated")

    def test_blank_reviews_and_changed_sources_do_not_pass(self):
        self.prepare()
        blank = json.loads((self.reviewer / "review-template.json").read_text(encoding="utf-8"))
        blank["reviewer"] = "hypothetical-component-reviewer"
        with self.assertRaises(ValueError): V.assess(self.custodian, blank, self.reviewer)
        review = self.hypothetical_review()
        first = next(iter(self.contract["cases"].values()))
        (self.custodian / first["candidate"]).write_text("Changed", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Prepared source/candidate differs"): V.assess(self.custodian, review, self.reviewer)

    def test_outputs_are_exclusive_and_overlap_is_rejected(self):
        for a, b in ((self.reviewer, self.reviewer), (self.reviewer, self.reviewer / "child"), (self.custodian / "child", self.custodian)):
            with self.assertRaises(ValueError): P.prepare(FIXTURE, a, b)
        self.assertFalse(self.reviewer.exists())
        self.prepare()
        before = (self.custodian / "key.json").read_bytes()
        with self.assertRaises(ValueError): P.prepare(FIXTURE, self.reviewer, self.custodian)
        self.assertEqual((self.custodian / "key.json").read_bytes(), before)

    def test_invalid_or_private_contracts_are_rejected(self):
        mutations = [lambda d: d.update(classification="customer_private"), lambda d: d.update(cases=[]),
                     lambda d: d["cases"].append(copy.deepcopy(d["cases"][0])),
                     lambda d: d["cases"][0]["expected"].update(requiredCriteria=["UNKNOWN"]),
                     lambda d: d["cases"][0].update(stage="runtime"),
                     lambda d: d["cases"][0].update(profile="procurement"),
                     lambda d: d["criteria"]["C-BINDING"].update(expectedVerdict="rewrite"),
                     lambda d: d.update(ownerRole="any_user"), lambda d: d.update(executionStatus="pass"),
                     lambda d: d.update(pairs=[{"left": "S01", "right": "UNKNOWN", "relation": "equivalent"}])]
        for mutate in mutations:
            data = copy.deepcopy(self.data)
            mutate(data)
            with self.assertRaises(ValueError): P.validate(data)

    def test_failure_or_interrupt_never_marks_preparation_complete(self):
        for kind in ("sync", "interrupt", "seal-interrupt"):
            reviewer, custodian = self.root / (kind + "-review"), self.root / (kind + "-key")
            if kind == "sync":
                context = patch.object(P.os, "fsync", side_effect=OSError("Synthetic disk fault"))
            else:
                rename = Path.rename
                def interrupted(source, target):
                    if Path(target).name == ("preparation.json" if kind == "seal-interrupt" else "manifest.json"): raise KeyboardInterrupt()
                    return rename(source, target)
                context = patch.object(Path, "rename", interrupted)
            with context:
                with self.assertRaises((OSError, KeyboardInterrupt)): P.prepare(FIXTURE, reviewer, custodian)
            self.assertFalse((custodian / "preparation.json").exists())
            with self.assertRaises(ValueError): P.prepare(FIXTURE, reviewer, custodian)

    def test_semantic_cli_frozen_record_and_exclusive_result(self):
        self.prepare()
        obs = self.custodian / "review.json"
        obs.write_text(json.dumps(self.hypothetical_review()), encoding="utf-8")
        args = [sys.executable, str(ROOT / "evals/semantic/verify.py"), "--run", str(self.custodian),
                "--reviewer-packet", str(self.reviewer), "--observations", "review.json", "--output", "checked.json"]
        completed = subprocess.run(args, capture_output=True, text=True)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        output = json.loads((self.custodian / "checked.json").read_text(encoding="utf-8"))
        self.assertEqual(output["observationsSha256"], P.io.sha(obs.read_bytes()))
        self.assertEqual(output["approval"], "not_granted")
        self.assertEqual(subprocess.run(args, capture_output=True).returncode, 2)

    def test_cli_prepares_without_judging_and_blocks_overwrite(self):
        args = [sys.executable, str(ROOT / "evals/semantic/prepare.py"), "--dataset", str(FIXTURE),
                "--reviewer-output", str(self.reviewer), "--custodian-output", str(self.custodian)]
        first = subprocess.run(args, capture_output=True, text=True)
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(json.loads(first.stdout)["status"], "prepared_not_reviewed")
        self.assertEqual(subprocess.run(args, capture_output=True).returncode, 2)


if __name__ == "__main__":
    unittest.main()
