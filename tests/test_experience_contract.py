"""Synthetic offline regression tests. No Oracle, model or customer-case operations."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import unittest
import app_rubric_stub

import test_readiness as base
gate = base.gate

SPEC = importlib.util.spec_from_file_location("experience", Path(__file__).resolve().parents[1] / "core/experience.py")
experience = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(experience)


class ExperienceTests(unittest.TestCase):
    def setUp(self):
        self.fixture = base.ReadinessTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.root = self.fixture.root
        self.fixture.manifest.update(artifactProfile="agentic_application", features=[], review={"status": "pending"})
        self.fixture.manifest['instructionContract'].pop('workflowRubric',None)
        self.fixture.state["versions"]["reviewedSpecification"] = None
        for key, kind in gate.required_criteria(self.fixture.manifest, gate.load_profiles()).items():
            self.fixture.manifest["checks"][key] = {
                "status": "resolved" if kind == "business" else "pending", "owner": "synthetic business owner" if kind == "business" else "aistudio",
                "finding": "Synthetic reviewed business decision" if kind == "business" else "Technical discovery delegated, not verified",
                "nextAction": "Review instruction" if kind == "business" else "Verify after instruction handoff, before use",
                "evidenceLevel": "decision" if kind == "business" else "unknown", "evidence": ["business.md"]}
            if kind == "technical":
                self.fixture.manifest["checks"][key].update(instructionDisposition="builder_stage", stopRule="verify_before_use", handoffEvidence=["builder.md"])
        self.value = {
            "schemaVersion": "1.0", "kind": "agentic_application", "purpose": "Show team leave without changes",
            "audience": "Line managers", "record_scope": "Current requester's direct reports only",
            "launch_context": "Resolve runtime requester; a selected employee is optional and must be in scope",
            "first_load": "Show team leave summary and a list", "query_behavior": "Clarify ambiguous scope and refuse unrelated requests before data calls",
            "views": [{"id": "team", "purpose": "Browse authorized leave", "fields": ["Employee name", "Start date"],
                       "population": "All authorized direct reports", "display_limit": 8, "ranking": "Start date ascending; employee number breaks ties",
                       "loading": "Show loading state", "empty": "No matching approved leave", "error": "Show unavailable rather than zero",
                       "navigation": "Open selected employee detail without changing record scope"}],
            "actions": [], "communications": {"mode": "none", "recipients": "No recipients", "confirmation": "No communication actions", "recovery": "No sends or resends"},
            "accuracy": {"population_for_totals": "All authorized matching records, independent of the eight-row display",
                         "calculation_rules": "Count complete verified records only; do not invent totals", "missing_values": "Display unavailable values explicitly",
                         "critical_facts": [{"id": "privacy", "text": "Exclude diagnoses and medical notes.", "requirement_ids": ["REQ-001"]}]},
            "resilience": {k: "Synthetic explicit policy: stop unsafe dependent work and report " + k + " truthfully" for k in experience.RESILIENCE},
            "acceptance": self.cases(experience.CASE_KINDS),
        }
        (self.root / "policy.md").write_text("Synthetic explicit confirmation and read-only capability policy; not real approval.", encoding="utf-8")
        self.sync()

    def cases(self, kinds):
        return [{"id": "case-" + k, "kind": k, "requirement_ids": ["REQ-001"], "scenario": "Synthetic " + k,
                 "expected": ["Preserve explicit business scope and report the actual result"]} for k in sorted(kinds)]

    def policy(self):
        return [{"path": "policy.md", "sha256": hashlib.sha256((self.root / "policy.md").read_bytes()).hexdigest()}]

    def sync(self, anchors=True):
        if anchors:
            for name in ("requirements.md", "instruction.md", "tests.md"):
                (self.root / name).write_text("| REQ-001 | Synthetic business requirement |\n" + "\n".join(experience.anchors(self.value)), encoding="utf-8")
        (self.root / "experience.json").write_text(json.dumps(self.value, indent=2), encoding="utf-8")
        self.fixture.manifest["instructionContract"]["experienceContract"] = {
            "path": "experience.json", "sha256": hashlib.sha256((self.root / "experience.json").read_bytes()).hexdigest()}
        self.fixture.refresh()
        import business_rules_stub
        business_rules_stub.attach(self.root, self.fixture.manifest)
        if 'autonomous_outcomes' not in self.fixture.manifest['features']:
            app_rubric_stub.attach(self.root, self.fixture.manifest, self.value)
        else:
            self.fixture.manifest['instructionContract'].pop('appRubric', None)
        self.fixture.save()

    def claw(self):
        self.fixture.manifest["features"] = ["autonomous_outcomes"]
        for key, kind in gate.CRITERIA["autonomous_outcomes"].items():
            row = copy.deepcopy(self.fixture.manifest["checks"]["transport_and_capabilities" if kind == "technical" else "scope_and_actions"])
            self.fixture.manifest["checks"][key] = row
        self.value.update(kind="fusion_claw", views=[])
        self.value["outcome"] = {
            "goal": "Prepare an evidence-grounded team leave coverage brief", "mode": "Research",
            "evidence_requirements": ["Authorized approved leave and agreed business calendar"], "deliverables": ["Coverage brief with cited evidence and gaps"],
            "skills": [{"id": "coverage", "purpose": "Prepare coverage brief", "approach": "Use verified evidence",
                        "decision_rules": "Preserve business policy", "validation": "Reconcile source facts", "evidence": "Cite verified source values",
                        "blockers": "Escalate missing evidence", "completion": "All required sections and evidence present"}],
            "allowed_capabilities": [{"id": "leave-read", "purpose": "Read scoped leave", "effect": "read_only",
                                      "approval_policy": "No business mutations; verify requester access", "policy_evidence": self.policy()}],
            "completion_evidence": "Brief complete and supported by verified evidence; otherwise incomplete",
            "blocker_handling": "Do not substitute missing evidence", "escalation": "Ask business owner only about business decisions",
            "cancellation": "Stop further dependent work and report completed effects", "resume": "Resume only on explicit request after reconciling prior effects",
            "limits": "One requested analysis; no scheduling, writes or notifications", "prohibited_actions": ["Employment decisions", "Medical details", "Business writes"]}
        self.value["acceptance"] = self.cases(experience.CASE_KINDS | {"unsupported_goal", "insufficient_evidence", "autonomy_boundary", "cancel_resume"})
        self.sync()

    def approve(self):
        self.fixture.manifest["review"] = {"status": "approved", "reviewer": "Synthetic business owner", "reviewerRole": "business_owner",
            "date": "2026-11-24", "instructionScope": "Synthetic instruction review only", "requirements": "1", "specification": "2",
            "evidence": "business.md", "subjectDigest": gate.subject_digest(self.fixture.manifest)}
        self.fixture.state["versions"]["reviewedSpecification"] = "2"
        self.fixture.save()

    def review(self):
        return gate.assess(self.root, "instruction_review")

    def test_application_review_then_approval_not_build(self):
        self.assertTrue(self.review()["ready"])
        self.assertEqual(gate.assess(self.root)["marker"], "INSTRUCTION_AWAITING_APPROVAL")
        self.approve()
        self.assertEqual(gate.assess(self.root)["marker"], "INSTRUCTION_COMPLETE")
        self.assertFalse(gate.assess(self.root, "build")["ready"])

    def test_claw_uses_app_profile_and_delegates_native_work(self):
        self.claw()
        self.assertTrue(self.review()["ready"])
        self.assertTrue(all(o["status"] == "pending" for o in self.review()["buildObligations"]))
        self.approve()
        self.assertEqual(gate.assess(self.root)["marker"], "INSTRUCTION_COMPLETE")
        self.assertFalse(gate.assess(self.root, "build")["ready"])

    def test_old_app_without_contract_fails_closed(self):
        self.fixture.manifest["instructionContract"].pop("experienceContract")
        self.fixture.save()
        self.assertFalse(self.review()["ready"])

    def test_each_app_decision_is_mandatory(self):
        original = copy.deepcopy(self.value)
        for key in original:
            with self.subTest(key=key):
                self.value = copy.deepcopy(original)
                del self.value[key]
                self.sync(anchors=False)
                self.assertFalse(self.review()["ready"])

    def test_each_resilience_policy_and_no_unknown_placeholder(self):
        for key in experience.RESILIENCE:
            original = self.value["resilience"][key]
            self.value["resilience"][key] = "TBD"
            self.sync()
            self.assertFalse(self.review()["ready"], key)
            self.value["resilience"][key] = original

    def test_missing_empty_partial_and_recovery_cases_fail(self):
        for kind in experience.CASE_KINDS:
            original = self.value["acceptance"]
            self.value["acceptance"] = [c for c in original if c["kind"] != kind]
            self.sync()
            self.assertFalse(self.review()["ready"], kind)
            self.value["acceptance"] = original

    def test_real_fact_must_appear_in_all_three_documents(self):
        for name in ("requirements.md", "instruction.md", "tests.md"):
            self.sync()
            p = self.root / name
            p.write_text(p.read_text().replace("Exclude diagnoses and medical notes.", "Include medical notes."))
            self.fixture.refresh()
            self.assertFalse(self.review()["ready"], name)

    def test_changed_display_limit_and_ranking_need_matching_instruction(self):
        self.value["views"][0]["display_limit"] = 10
        self.value["views"][0]["ranking"] = "Unapproved alternative native ranking"
        self.sync(anchors=False)
        self.assertFalse(self.review()["ready"])

    def test_changed_contract_ref_invalidates_prior_approval(self):
        self.approve()
        self.value["accuracy"]["missing_values"] = "New explicitly reviewed missing-value rule"
        self.sync()
        self.assertTrue(self.review()["ready"])
        self.assertEqual(gate.assess(self.root)["marker"], "INSTRUCTION_AWAITING_APPROVAL")

    def test_unfingerprinted_policy_change_is_rejected(self):
        self.claw()
        (self.root / "policy.md").write_text("Different policy")
        self.assertFalse(self.review()["ready"])

    def test_claw_requires_feature_and_application_profile(self):
        self.claw()
        self.fixture.manifest["features"] = []
        self.fixture.save()
        self.assertFalse(self.review()["ready"])
        self.fixture.manifest.update(features=["autonomous_outcomes"], artifactProfile="workflow")
        self.fixture.save()
        self.assertFalse(self.review()["ready"])

    def test_research_never_authorizes_writes_or_sends(self):
        self.claw()
        self.value["outcome"]["allowed_capabilities"][0]["effect"] = "write"
        self.sync()
        self.assertFalse(self.review()["ready"])

    def test_claw_completion_evidence_and_boundaries_required(self):
        self.claw()
        original = copy.deepcopy(self.value)
        for key in experience.OUTCOME:
            self.value = copy.deepcopy(original)
            del self.value["outcome"][key]
            self.sync(anchors=False)
            self.assertFalse(self.review()["ready"], key)

    def test_write_actions_require_policy_and_failure_acceptance(self):
        self.value["actions"] = [{"id": "note", "purpose": "Change approved note", "effect": "write", "target": "Explicit authorized selected record",
            "confirmation": "required", "policy_evidence": self.policy(), "validation": "Preview and validate business values",
            "success": "Refresh verified persisted change", "failure": "Report failed/unconfirmed state", "retry": "No automatic retry", "refresh": "Re-read within scope"}]
        self.sync()
        self.assertFalse(self.review()["ready"])
        self.value["acceptance"] += self.cases({"confirmation_rejected", "duplicate_submission", "write_failure"})
        self.sync()
        self.assertTrue(self.review()["ready"])
        self.value["actions"][0]["confirmation"] = "TBD"
        self.sync()
        self.assertFalse(self.review()["ready"])

    def test_notification_cannot_hide_in_none_or_draft_only(self):
        self.value["communications"]["mode"] = "send"
        self.sync()
        self.assertFalse(self.review()["ready"])

    def test_full_auto_write_needs_explicit_policy_and_fault_cases(self):
        self.claw()
        self.value["outcome"]["mode"] = "Full Auto"
        self.value["outcome"]["allowed_capabilities"][0]["effect"] = "write"
        self.sync()
        self.assertFalse(self.review()["ready"])
        self.value["acceptance"] += self.cases({"duplicate_submission", "write_failure"})
        self.sync()
        self.assertTrue(self.review()["ready"])
        self.value["outcome"]["allowed_capabilities"][0]["policy_evidence"] = []
        self.sync()
        self.assertFalse(self.review()["ready"])

    def test_duplicate_ids_and_escaping_evidence_are_rejected(self):
        self.value["views"].append(copy.deepcopy(self.value["views"][0]))
        self.sync()
        self.assertFalse(self.review()["ready"])
        self.value["views"].pop()
        self.claw()
        self.value["outcome"]["allowed_capabilities"][0]["policy_evidence"] = [{"path": "../outside.md", "sha256": "0" * 64}]
        self.sync()
        self.assertFalse(self.review()["ready"])

    def test_outcome_notification_policy_cannot_hide_behind_no_send(self):
        self.claw()
        self.value["outcome"]["mode"] = "Full Auto"
        self.value["outcome"]["allowed_capabilities"][0]["effect"] = "notification"
        self.value["acceptance"] += self.cases({"duplicate_submission", "write_failure"})
        self.sync()
        self.assertFalse(self.review()["ready"])

    def test_outcome_actions_must_fit_capability_effect_policy(self):
        self.claw()
        self.value["outcome"]["mode"] = "Full Auto"
        self.value["actions"] = [{"id": "update", "purpose": "Approved test change", "effect": "write", "target": "Selected authorized record",
            "confirmation": "required", "policy_evidence": self.policy(), "validation": "Validate preview", "success": "Refresh persisted state",
            "failure": "Report uncertain effect", "retry": "No automatic repeat", "refresh": "Re-read within scope"}]
        self.value["acceptance"] += self.cases({"confirmation_rejected", "duplicate_submission", "write_failure"})
        self.sync()
        self.assertFalse(self.review()["ready"])
        self.value["outcome"]["allowed_capabilities"][0]["effect"] = "write"
        self.sync()
        self.assertTrue(self.review()["ready"])

    def test_schema_matches_valid_contracts_and_rejects_bad_shapes(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest("Optional development jsonschema is not installed")
        root = Path(__file__).resolve().parents[1]
        schema = json.loads((root / "schemas/experience-contract.schema.json").read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.validate(self.value, schema)
        readiness_schema = json.loads((root / "schemas/readiness.schema.json").read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(readiness_schema)
        self.claw()
        jsonschema.validate(self.value, schema)
        for key in experience.OUTCOME:
            invalid = copy.deepcopy(self.value)
            del invalid["outcome"][key]
            self.assertFalse(jsonschema.Draft202012Validator(schema).is_valid(invalid), key)
        invalid = copy.deepcopy(self.value)
        invalid["unexpected"] = True
        self.assertFalse(jsonschema.Draft202012Validator(schema).is_valid(invalid))

    def test_template_starters_cannot_be_completed_instructions(self):
        root = Path(__file__).resolve().parents[1]
        for kind in ("agentic-app", "fusion-claw"):
            with self.subTest(kind=kind):
                self.value = json.loads((root / f"templates/{kind}-business-contract.json").read_text(encoding="utf-8"))
                if kind == "fusion-claw":
                    self.fixture.manifest["features"] = ["autonomous_outcomes"]
                self.sync()
                self.assertFalse(self.review()["ready"])

    def test_approved_export_includes_companion_in_assessed_snapshot(self):
        self.claw()
        self.approve()
        result = gate.export(self.root, self.root / "handoff/instruction.md")
        self.assertEqual(result["publicationState"], "committed")
        inputs = {r["path"] for r in result["receipt"]["inputs"]}
        self.assertIn("experience.json", inputs)
        self.assertIn("policy.md", inputs)
        self.assertEqual((self.root / "handoff/instruction.md").read_bytes(), (self.root / "instruction.md").read_bytes())

    def test_duplicate_ids_bad_limits_and_unknown_requirement_fail(self):
        self.value["views"][0]["display_limit"] = True
        self.sync()
        self.assertFalse(self.review()["ready"])
        self.value["views"][0]["display_limit"] = 8
        self.value["accuracy"]["critical_facts"][0]["requirement_ids"] = ["REQ-999"]
        self.sync()
        self.assertFalse(self.review()["ready"])

    def test_workflow_digest_unchanged_from_pre_change_checker(self):
        # Reproduce the documented old digest algorithm without depending on ignored files.
        f = base.ReadinessTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        m = f.manifest
        old_payload = {"subjectRoles": m["instructionContract"]["subjectRoles"], "subjects": sorted(m["instructionContract"]["subjects"], key=lambda r: r["path"]),
            "casePlan": m["instructionContract"]["casePlan"], "features": sorted(m["features"]), "artifactProfile": m["artifactProfile"],
            "profileDefinition": gate.load_profiles()["workflow"], "builderRoute": m["builderRoute"], "separationOfDuties": m["separationOfDuties"]}
        wanted = hashlib.sha256(json.dumps(old_payload, sort_keys=True).encode()).hexdigest()
        legacy = copy.deepcopy(m)
        legacy.pop('businessRules')
        legacy.pop('scope')
        legacy['instructionContract'].pop('workflowRubric')
        self.assertEqual(gate.subject_digest(legacy), wanted)
        self.assertNotEqual(gate.subject_digest(m), wanted)
        self.assertEqual(gate.assess(f.root)["marker"], "INSTRUCTION_COMPLETE")


if __name__ == "__main__":
    unittest.main()
