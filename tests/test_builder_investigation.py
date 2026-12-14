"""Regressions for bounded builder investigation, independent of artifact type."""
import copy
import unittest

from core.builder_investigation import assess


def attempt(identifier="1", kind="initial", outcome="fail", effect="none"):
    return {"id": identifier, "kind": kind, "outcome": outcome,
            "sideEffectState": effect, "evidenceRefs": ["evidence/result.json"]}


def ledger(*attempts):
    return {"builderRoute": "aistudio", "artifactProfile": "workflow",
            "boundaryId": "runtime.identity", "attempts": list(attempts)}


class InvestigationTests(unittest.TestCase):
    def test_initial_failure_allows_bounded_triage(self):
        self.assertEqual(assess(ledger(attempt()))["status"], "bounded_triage")

    def test_diagnostic_failure_still_allows_one_repair(self):
        self.assertEqual(assess(ledger(attempt(), attempt("2", "diagnostic")))["status"], "bounded_triage")

    def test_failed_repair_stops(self):
        self.assertEqual(assess(ledger(attempt(), attempt("2", "repair")))["status"], "blocked")

    def test_three_failures_stop_even_when_mislabelled(self):
        self.assertEqual(assess(ledger(*(attempt(str(i)) for i in range(3))))["status"], "blocked")

    def test_preflight_does_not_count_as_runtime(self):
        self.assertEqual(assess(ledger(attempt(kind="preflight")))["status"], "needs_evidence")

    def test_no_attempts_are_not_pass(self):
        self.assertEqual(assess(ledger())["status"], "needs_evidence")

    def test_side_effects_require_reconciliation(self):
        for effect in ("possible", "confirmed"):
            with self.subTest(effect=effect):
                self.assertEqual(assess(ledger(attempt(outcome="pass", effect=effect)))["status"], "reconcile")

    def test_missing_evidence_or_effect_is_invalid(self):
        for key in ("sideEffectState", "evidenceRefs"):
            item = attempt()
            del item[key]
            with self.subTest(key=key), self.assertRaises(ValueError):
                assess(ledger(item))

    def test_duplicate_attempt_ids_rejected(self):
        with self.assertRaises(ValueError):
            assess(ledger(attempt(), attempt()))

    def test_pass_never_grants_permission_and_profiles_are_generic(self):
        for profile in ("workflow", "reporting", "data_conversion", "integration"):
            item = ledger(attempt(outcome="pass"))
            item["artifactProfile"] = profile
            result = assess(item)
            self.assertEqual(result["status"], "observed_pass")
            self.assertIs(result["grantsExecutionPermission"], False)

    def test_not_run_and_blocked_are_not_pass(self):
        for outcome in ("not_run", "blocked"):
            self.assertEqual(assess(ledger(attempt(outcome=outcome)))["status"], "needs_evidence")

    def test_appending_pass_cannot_erase_failed_repair(self):
        item = ledger(attempt(kind="repair"), attempt("2", outcome="pass"))
        self.assertEqual(assess(copy.deepcopy(item))["status"], "blocked")
