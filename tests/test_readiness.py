"""Instruction quality/approval must not be confused with technical build proof."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import rubric_stub
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("readiness", Path(__file__).resolve().parents[1] / "core/readiness.py")
gate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gate)


class ReadinessTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        names = {"requirements": "requirements.md", "workflow-spec": "spec.md", "build-prompt": "instruction.md",
                 "acceptance-tests": "tests.md", "business-review": "business.md", "builder-obligations": "builder.md"}
        for name in names.values():
            (self.root / name).write_text("| REQ-001 | Synthetic requirement |\nSynthetic reviewed evidence", encoding="utf-8")
        (self.root / "check.md").write_text("Synthetic assistant checklist, not human approval", encoding="utf-8")
        self.state = {"customerContext": "synthetic", "useCase": "synthetic-case", "artifacts": {**names, "readiness": "readiness.json"},
                      "versions": {"requirements": "1", "specification": "2", "reviewedSpecification": "2"}}
        self.manifest = {"artifactProfile": "workflow", "builderRoute": "aistudio", "separationOfDuties": {"requireDistinctApprovers": False}, "schemaVersion": "2.0", "features": ["employee_data", "absence_metric", "notifications"],
                         "versions": {"requirements": "1", "specification": "2"}, "checks": {},
                         "review": {"status": "approved", "reviewer": "Synthetic owner", "reviewerRole": "business_owner", "date": "2026-11-21",
                                    "instructionScope": "Instruction for detailed build-prompt preparation only",
                                    "requirements": "1", "specification": "2", "evidence": "business.md"},
                         "buildReview": {"status": "pending"},
                         "instructionContract": {"policyVersion": "instruction-quality-1.0", "subjects": [],
                            "reviewEvidence": "check.md", "knownUnsupportedRequirements": [],
                            "checks": {k: {"status": "pass", "finding": "Synthetic evidence-backed finding",
                                           "evidence": ["check.md"]} for k in gate.QUALITY_CHECKS}}}
        for checks in gate.CRITERIA.values():
            for key, kind in checks.items():
                row = {"status": "resolved" if kind == "business" else "pending", "owner": "synthetic owner",
                       "finding": "Synthetic decision or explicitly delegated work", "nextAction": "Verify before use",
                       "evidenceLevel": "decision" if kind == "business" else "unknown", "evidence": ["business.md"]}
                if kind == "technical":
                    row.update(instructionDisposition="builder_stage", stopRule="verify_before_use", handoffEvidence=["builder.md"])
                self.manifest["checks"][key] = row
        (self.root / "cases.json").write_text(json.dumps({"cases": [
            {"id": k, "kind": k, "input": "Synthetic business request", "expected": ["Observable result"],
             "execution": {"status": "not_run", "evidence": []}} for k in gate.CASE_KINDS]}), encoding="utf-8")
        self.manifest["instructionContract"]["casePlan"] = {"path": "cases.json", "sha256": hashlib.sha256((self.root / "cases.json").read_bytes()).hexdigest()}
        self.refresh()
        self.manifest['scope'] = {'domain':'fusion_hcm','purpose':'agent_authoring',
            'policySha256':gate.scope_module().sha(gate.scope_module().BASELINE.read_bytes()),'evidence':['requirements.md']}
        rubric_stub.attach(self.root,self.manifest)
        self.manifest["review"]["subjectDigest"] = gate.subject_digest(self.manifest)
        self.save()

    def approve_build(self):
        (self.root / "build-plan.md").write_text("Synthetic technical plan", encoding="utf-8")
        (self.root / "technical.md").write_text("Synthetic verified technical contract", encoding="utf-8")
        (self.root / "technical-review.md").write_text("Synthetic technical reviewer approval evidence", encoding="utf-8")
        def ref(name):
            return {"path": name, "sha256": hashlib.sha256((self.root / name).read_bytes()).hexdigest()}
        self.state["buildContext"] = {"environment": "synthetic-dev", "identityScope": "synthetic intended-role scope"}
        self.state["modes"] = {"discovery": "authorized_read_only", "artifacts": "local_build"}
        for key, kind in gate.required_criteria(self.manifest, gate.load_profiles()).items():
            if kind == "technical":
                self.manifest["checks"][key].update(status="verified", evidenceLevel="contract_and_setup", evidence=["technical.md"])
        self.manifest["buildContract"] = {"policyVersion": "build-review-1.0", "plan": "build-plan.md",
            "subjects": [ref("build-plan.md")], "technicalEvidence": [ref("technical.md")],
            "toolVersions": {"aistudio": "synthetic-version"}, "reviewEvidence": ref("technical-review.md")}
        self.manifest["buildReview"] = {**self.manifest["review"], "reviewerRole": "technical_reviewer", "buildScope": "Synthetic local build", "evidence": "technical-review.md"}
        self.manifest["buildReview"].pop("instructionScope", None)
        self.manifest["buildReview"]["subjectDigest"] = gate.build_subject_digest(self.root, self.state, self.manifest)
        self.save()

    def refresh(self):
        self.manifest["instructionContract"]["subjectRoles"] = {
            k: self.state["artifacts"][k] for k in ("requirements", "workflow-spec", "build-prompt", "acceptance-tests", "business-review", "builder-obligations")}
        self.manifest["instructionContract"]["subjects"] = [
            {"path": self.state["artifacts"][key], "sha256": hashlib.sha256((self.root / self.state["artifacts"][key]).read_bytes()).hexdigest()}
            for key in ("requirements", "workflow-spec", "build-prompt", "acceptance-tests", "business-review", "builder-obligations")]
        self.save()

    def save(self):
        (self.root / "state.json").write_text(json.dumps(self.state), encoding="utf-8")
        (self.root / "readiness.json").write_text(json.dumps(self.manifest), encoding="utf-8")

    def test_pending_technical_work_allows_instruction_not_build(self):
        self.assertEqual(gate.assess(self.root)["marker"], "INSTRUCTION_COMPLETE")
        self.assertEqual(gate.assess(self.root, "build")["marker"], "BUILD_NOT_READY")
        self.assertTrue(all(x["status"] == "pending" for x in gate.assess(self.root)["buildObligations"]))

    def test_review_marker_does_not_imply_approval(self):
        self.manifest["review"] = {"status": "pending"}
        self.state["versions"]["reviewedSpecification"] = None
        self.save()
        self.assertEqual(gate.assess(self.root, "review")["marker"], "INSTRUCTION_READY_FOR_REVIEW")
        self.assertEqual(gate.assess(self.root)["marker"], "INSTRUCTION_AWAITING_APPROVAL")

    def test_all_missing_business_items_block_instruction(self):
        original = copy.deepcopy(self.manifest)
        for group in [gate.required_criteria(self.manifest, gate.load_profiles())]:
            for key, kind in group.items():
                if kind != "business":
                    continue
                for disposition in ("missing", "pending", "not_applicable"):
                    with self.subTest(key=key, disposition=disposition):
                        self.manifest = copy.deepcopy(original)
                        if disposition == "missing":
                            del self.manifest["checks"][key]
                        else:
                            self.manifest["checks"][key]["status"] = disposition
                        self.save()
                        self.assertFalse(gate.assess(self.root, "review")["ready"])

    def test_technical_work_cannot_be_omitted_or_silently_deferred(self):
        for field in ("owner", "nextAction", "instructionDisposition", "stopRule", "handoffEvidence"):
            with self.subTest(field=field):
                original = self.manifest["checks"]["population_binding"].copy()
                self.manifest["checks"]["population_binding"].pop(field)
                self.save()
                self.assertFalse(gate.assess(self.root, "review")["ready"])
                self.manifest["checks"]["population_binding"] = original

    def test_false_verified_metadata_is_rejected(self):
        row = self.manifest["checks"]["absence_contract_and_paging"]
        row.update(status="verified", evidenceLevel="metadata_only")
        self.save()
        self.assertFalse(gate.assess(self.root)["ready"])

    def test_each_quality_check_required(self):
        original = copy.deepcopy(self.manifest)
        for key in gate.QUALITY_CHECKS:
            for value in (None, "pending", "fail"):
                self.manifest = copy.deepcopy(original)
                if value is None:
                    del self.manifest["instructionContract"]["checks"][key]
                else:
                    self.manifest["instructionContract"]["checks"][key]["status"] = value
                self.save()
                self.assertFalse(gate.assess(self.root, "review")["ready"])

    def test_known_unsupported_is_not_an_ordinary_build_obligation(self):
        self.manifest["instructionContract"]["knownUnsupportedRequirements"] = ["REQ-001 is unsupported"]
        self.save()
        self.assertFalse(gate.assess(self.root, "review")["ready"])

    def test_changed_instruction_or_subject_requires_recheck(self):
        for key in ("requirements", "workflow-spec", "build-prompt", "acceptance-tests", "business-review", "builder-obligations"):
            target = self.root / self.state["artifacts"][key]
            original = target.read_bytes()
            target.write_text("Changed after check", encoding="utf-8")
            self.assertFalse(gate.assess(self.root)["ready"])
            target.write_bytes(original)

    def test_missing_req_coverage_fails_even_with_updated_fingerprints(self):
        for key in ("build-prompt", "acceptance-tests"):
            target = self.root / self.state["artifacts"][key]
            original = target.read_bytes()
            target.write_text("No requirement mapping", encoding="utf-8")
            self.refresh()
            self.assertFalse(gate.assess(self.root, "review")["ready"])
            target.write_bytes(original)

    def test_optional_numeric_quality_cannot_be_fabricated_or_required(self):
        self.assertNotIn("quality-review", self.state["artifacts"])
        self.assertTrue(gate.assess(self.root)["ready"])
        self.assertNotIn("score", gate.assess(self.root)["instructionQuality"])

    def test_stale_versions_and_approval_fail(self):
        self.manifest["versions"]["requirements"] = "old"
        self.save()
        self.assertFalse(gate.assess(self.root)["ready"])
        self.manifest["versions"]["requirements"] = "1"
        self.manifest["review"]["specification"] = "old"
        self.save()
        self.assertFalse(gate.assess(self.root)["ready"])

    def test_instruction_approval_is_not_build_approval(self):
        self.assertFalse(gate.assess(self.root, "build")["ready"])
        self.approve_build()
        self.assertEqual(gate.assess(self.root, "build")["marker"], "BUILD_READY")

    def test_legacy_manifest_requires_explicit_migration(self):
        self.manifest["schemaVersion"] = "1.0"
        self.save()
        self.assertFalse(gate.assess(self.root)["ready"])

    def test_missing_manifest_or_feature_not_a_pass(self):
        self.manifest["features"].append("unknown")
        self.save()
        self.assertFalse(gate.assess(self.root)["ready"])
        del self.state["artifacts"]["readiness"]
        self.save()
        self.assertFalse(gate.assess(self.root)["ready"])

    def test_unsafe_or_missing_handoff_evidence_blocks(self):
        for path in ("../outside", "C:/secret", "missing.md"):
            self.manifest["checks"]["role_grants"]["handoffEvidence"] = [path]
            self.save()
            self.assertFalse(gate.assess(self.root)["ready"])

    def test_unknown_purpose_cannot_skip_approval(self):
        self.assertFalse(gate.assess(self.root, "invented")["ready"])

    def test_export_only_after_instruction_approval_and_no_overwrite(self):
        target = self.root / "handoff/approved.md"
        self.manifest["review"] = {"status": "pending"}
        self.save()
        self.assertFalse(gate.export(self.root, target)["ready"])
        self.assertFalse(target.exists())
        self.setUp_approval()
        self.assertTrue(gate.export(self.root, target)["ready"])
        self.assertEqual(target.read_bytes(), (self.root / "instruction.md").read_bytes())
        with self.assertRaises(FileExistsError):
            gate.export(self.root, target)

    def setUp_approval(self):
        self.manifest["review"] = {"status": "approved", "reviewer": "Synthetic owner", "reviewerRole": "business_owner", "date": "2026-11-21",
                                  "instructionScope": "Prepare technical build prompt", "requirements": "1", "specification": "2", "evidence": "business.md"}
        self.manifest["review"]["subjectDigest"] = gate.subject_digest(self.manifest)
        self.save()

    def test_refreshing_fingerprints_does_not_reapprove_changed_instruction(self):
        (self.root / "instruction.md").write_text("REQ-001 changed behavior", encoding="utf-8")
        self.refresh()
        self.assertFalse(gate.assess(self.root, "review")["ready"])
        rubric_stub.attach(self.root,self.manifest)  # Explicit new synthetic evaluation, not just refreshed subject hashes.
        self.save()
        self.assertTrue(gate.assess(self.root, "review")["ready"])
        self.assertFalse(gate.assess(self.root)["ready"])

    def test_requirement_shorthand_names_missing_ids_until_expanded(self):
        with (self.root/'requirements.md').open('a',encoding='utf-8') as handle:
            handle.write('\n| REQ-002 | Another synthetic requirement |\n')
        (self.root/'tests.md').write_text('REQ-001 and REQ-002',encoding='utf-8')
        (self.root/'instruction.md').write_text('REQ-001/002',encoding='utf-8')
        self.refresh()
        with self.assertRaisesRegex(ValueError,'build-prompt: REQ-002'):
            gate.instruction_contract(self.root.resolve(),self.state,self.manifest,gate.Snapshot(self.root.resolve()))
        (self.root/'instruction.md').write_text('REQ-001, REQ-002',encoding='utf-8')
        self.refresh()
        result=gate.instruction_contract(self.root.resolve(),self.state,self.manifest,gate.Snapshot(self.root.resolve()))
        self.assertEqual(result['requirementsCovered'],['REQ-001','REQ-002'])

    def test_malformed_contracts_fail_closed(self):
        original = copy.deepcopy(self.manifest)
        for value in ([], "invalid", None):
            self.manifest = copy.deepcopy(original)
            self.manifest["instructionContract"] = value
            self.save()
            self.assertFalse(gate.assess(self.root, "review")["ready"])
        self.manifest = copy.deepcopy(original)
        self.manifest["instructionContract"]["checks"]["builder_handoff"] = "pass"
        self.save()
        self.assertFalse(gate.assess(self.root, "review")["ready"])

    def test_domain_profiles_require_business_outcomes_and_delegate_implementation(self):
        original = copy.deepcopy(self.manifest)
        for profile in ("data_conversion", "reporting", "integration"):  # App contracts have dedicated stronger coverage.
            self.manifest = copy.deepcopy(original)
            self.manifest["artifactProfile"] = profile
            self.manifest.pop("businessRules", None)
            self.manifest['instructionContract'].pop('workflowRubric',None)
            self.manifest["builderRoute"] = gate.load_profiles()[profile]["builderRoutes"][0]
            self.save()
            self.assertFalse(gate.assess(self.root, "review")["ready"])
            for key, kind in gate.load_profiles()[profile]["criteria"].items():
                self.manifest["checks"][key] = copy.deepcopy(self.manifest["checks"]["scope_and_actions" if kind == "business" else "population_binding"])
            self.manifest["review"]["subjectDigest"] = gate.subject_digest(self.manifest)
            self.save()
            self.assertEqual(gate.assess(self.root)["marker"], "INSTRUCTION_COMPLETE")
            self.assertFalse(gate.assess(self.root, "build")["ready"])

    def test_profile_and_builder_route_must_agree(self):
        self.manifest.update(artifactProfile="data_conversion", builderRoute="aistudio")
        self.save()
        self.assertFalse(gate.assess(self.root, "review")["ready"])

    def test_required_case_categories_and_plan_fingerprint(self):
        (self.root / "cases.json").write_text(json.dumps({"cases": []}), encoding="utf-8")
        self.save()
        self.assertFalse(gate.assess(self.root, "review")["ready"])
        self.manifest["instructionContract"]["casePlan"]["sha256"] = hashlib.sha256((self.root / "cases.json").read_bytes()).hexdigest()
        self.save()
        self.assertFalse(gate.assess(self.root, "review")["ready"])

    def test_distinct_approvers_policy_is_enforced_for_build_only(self):
        self.manifest["separationOfDuties"]["requireDistinctApprovers"] = True
        self.manifest["review"]["subjectDigest"] = gate.subject_digest(self.manifest)
        self.approve_build()
        self.assertTrue(gate.assess(self.root)["ready"])
        self.assertFalse(gate.assess(self.root, "build")["ready"])
        self.manifest["buildReview"]["reviewer"] = "Different synthetic technical approver"
        self.save()
        self.assertTrue(gate.assess(self.root, "build")["ready"])

    def test_removing_feature_does_not_reuse_instruction_approval(self):
        self.manifest["features"].remove("notifications")
        self.save()
        self.assertFalse(gate.assess(self.root)["ready"])

    def test_wrong_approval_role_cannot_complete_instruction(self):
        self.manifest["review"]["reviewerRole"] = "technical_reviewer"
        self.save()
        self.assertFalse(gate.assess(self.root)["ready"])

    def test_authoring_only_route_still_blocks_after_technical_assertions(self):
        self.manifest.update(artifactProfile="reporting", builderRoute="domain_builder")
        self.manifest.pop("businessRules", None)
        self.manifest['instructionContract'].pop('workflowRubric',None)
        for key, kind in gate.load_profiles()["reporting"]["criteria"].items():
            self.manifest["checks"][key] = copy.deepcopy(self.manifest["checks"]["scope_and_actions" if kind == "business" else "population_binding"])
        self.manifest["review"]["subjectDigest"] = gate.subject_digest(self.manifest)
        self.approve_build()
        self.assertTrue(gate.assess(self.root)["ready"])
        self.assertIn("builder_route", [i["id"] for i in gate.assess(self.root, "build")["issues"]])

    def test_profile_definition_change_invalidates_approval(self):
        registry = {"schemaVersion": "1.0", "profiles": gate.load_profiles()}
        registry["profiles"]["workflow"]["label"] = "Changed registered profile"
        path = self.root / "changed-profiles.json"
        path.write_text(json.dumps(registry), encoding="utf-8")
        with patch.object(gate, "PROFILE_PATH", path):
            self.assertFalse(gate.assess(self.root)["ready"])

    def test_export_cannot_escape_handoff(self):
        with self.assertRaises(ValueError):
            gate.export(self.root, self.root / "elsewhere.md")


if __name__ == "__main__":
    unittest.main()
