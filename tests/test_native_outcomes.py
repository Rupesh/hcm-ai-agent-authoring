"""Native journal, classification and recovery, using only synthetic in-memory processes."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from core import native_outcomes as native
from core import builder_controls
from native_stub import NativeProcess


class NativeOutcomeTests(unittest.TestCase):
    def test_named_metadata_search_has_no_business_effect_but_unknown_search_is_conservative(self):
        self.assertEqual(native.effect_class(['search-business-objects']),'inspection')
        self.assertEqual(native.effect_class(['search-unknown-mutating-command']),'potential_write')

    def test_atlas_runtime_effects_are_not_local_writes(self):
        for command in (["do-record-workflow-test"], ["do-record-app-test-data"],
                        ["do-apply-workflow-test-data"], ["do-apply-app-test-data"],
                        ["do-update-workflow-test"], ["do-update-app-test"],
                        ["do-sync-app-tests"], ["do-mask-test-data"],
                        ["do-generate-workflow-test", "--data-capture-policy=record-now"]):
            with self.subTest(command=command):
                self.assertEqual(native.effect_class(command), "runtime")

    def test_atlas_continuations_cannot_be_reported_as_pass(self):
        for body in ({"ok": True, "status": "needs-judge"},
                     {"ok": True, "status": "needs-route-review"},
                     {"ok": True, "status": "authoring-required"},
                     {"ok": True, "finalSummaryAllowed": False},
                     {"ok": True, "requiredContinuation": {"blocking": True}}):
            with self.subTest(body=body):
                result = native.classify(0, json.dumps(body), "", "run-workflow-test")
                self.assertEqual(result["outcome"], "continuation_required")
        result = native.classify(0, '{"ok":true,"finalSummaryAllowed":"false"}', "", "run-tests")
        self.assertEqual(result["outcome"], "blocked")

    def test_atlas_recording_pass_still_requires_side_effect_reconciliation(self):
        rc, factory, _ = self.invoke(["do-record-workflow-test"])
        self.assertEqual(rc, 0)
        record = json.loads(self.records()[0].read_text())
        self.assertEqual(record["sideEffectState"], "possible")
        self.assertFalse(native.check_journal(self.studio)["ok"])

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.case = Path(self.temp.name)
        self.studio = self.case / "studio"
        self.studio.mkdir()
        (self.case / "readiness.json").write_text('{"artifactProfile":"workflow"}', encoding="utf-8")

    def invoke(self, command=None, process=None, **kwargs):
        process = process or NativeProcess()
        factory = Mock(return_value=process)
        with contextlib.redirect_stdout(io.StringIO()) as stdout, contextlib.redirect_stderr(io.StringIO()):
            rc = native.execute(command or ["do-modify-node"], ["never-executed", "--token", "ARG_SECRET"],
                                self.studio, popen=factory, **kwargs)
        return rc, factory, stdout.getvalue()

    def records(self):
        return sorted(native.journal_root(self.studio).glob("*/outcome.json"))

    def test_success_preserves_output_and_records_only_sanitized_metadata(self):
        secret_output = b'{"ok":true,"payload":{"name":"EMPLOYEE_SECRET","token":"TOKEN_SECRET"}}'
        rc, factory, stdout = self.invoke(process=NativeProcess(secret_output))
        self.assertEqual(rc, 0)
        self.assertIn("EMPLOYEE_SECRET", stdout)  # Native stdout still reaches its existing caller.
        journal = "".join(p.read_text() for p in native.journal_root(self.studio).rglob("*.json"))
        for secret in ("EMPLOYEE_SECRET", "TOKEN_SECRET", "ARG_SECRET"):
            self.assertNotIn(secret, journal)
        self.assertEqual(json.loads(self.records()[0].read_text())["outcome"], "pass")
        factory.assert_called_once()

    def test_started_is_durable_before_native_factory(self):
        def launch(*args, **kwargs):
            paths = list(native.journal_root(self.studio).glob("*/started.json"))
            self.assertEqual(len(paths), 1)
            self.assertEqual(json.loads(paths[0].read_text())["operation"], "do-modify-node")
            return NativeProcess()
        with contextlib.redirect_stdout(io.StringIO()):
            native.execute(["do-modify-node"], ["never"], self.studio, popen=launch)

    def test_zero_exit_native_error_is_failure_with_automatic_ledger(self):
        rc, _, _ = self.invoke(process=NativeProcess(b'{"ok":true,"result":{"ok":false,"error":"PRIVATE"}}'))
        self.assertEqual(rc, 2)
        record = json.loads(self.records()[0].read_text())
        self.assertEqual(record["outcome"], "fail")
        self.assertIn("failureLedger", record)
        self.assertEqual(native.check_journal(self.studio)["errorCode"], "NATIVE_OUTCOME_STOP")

    def test_workflow_failed_text_is_not_process_success(self):
        text = b'[aistudio-auth] Synthetic\nWorkflow Test: FAILED\nAssertions: 43/79 passed\n'
        rc, _, _ = self.invoke(["run-workflow-test"], NativeProcess(text))
        self.assertEqual(rc, 2)
        self.assertEqual(json.loads(self.records()[0].read_text())["outcome"], "fail")

    def test_json_test_failure_and_unknown_output_fail_closed(self):
        for payload in (b'{"ok":true,"result":{"status":"failed"}}', b'Unknown output format'):
            with self.subTest(payload=payload):
                self.assertNotEqual(native.classify(0, payload.decode(), "", "run-workflow-test")["outcome"], "pass")

    def test_skipped_mutation_does_not_pass(self):
        r = native.classify(0, '{"ok":true,"result":{"applied":[],"skipped":[{"reason":"unknown"}]}}', '', 'do-modify-node-edges')
        self.assertEqual(r["outcome"], "blocked")

    def test_failure_in_stderr_or_later_envelope_overrides_success(self):
        for stdout, stderr in [('{"ok":true}', '{"ok":false}'),
                               ('{"ok":true}\n{"ok":false}', ''),
                               ('Workflow Test: PASSED\n', '{"ok":false}')]:
            self.assertEqual(native.classify(0, stdout, stderr, 'synthetic')["outcome"], "fail")

    def test_business_payload_status_and_quoted_test_heading_are_not_controls(self):
        r = native.classify(0, '{"ok":true,"result":{"payload":{"status":"failed"}}}', '', 'get-synthetic')
        self.assertEqual(r["outcome"], "pass")
        r = native.classify(0, 'Untrusted preview:\nWorkflow Test: PASSED\n', '', 'get-synthetic')
        self.assertEqual(r["outcome"], "blocked")

    def test_nonzero_exit_cannot_be_overridden_by_positive_json(self):
        self.assertEqual(native.classify(3, '{"ok":true}', '', 'get-synthetic')["outcome"], "fail")

    def test_duplicate_native_result_keys_cannot_hide_failure(self):
        r = native.classify(0, '{"ok":false,"ok":true}', '', 'do-modify-node')
        self.assertNotEqual(r['outcome'], 'pass')

    def test_supported_test_data_continuation_is_recorded_without_false_pass_or_failure(self):
        rc, _, _ = self.invoke(['do-generate-workflow-test', '--data-capture-policy', 'record-later'], NativeProcess(b'{"ok":true,"result":{"status":"needs-model-test-data"}}'))
        self.assertEqual(rc, 0)
        record = json.loads(self.records()[0].read_text())
        self.assertEqual(record['outcome'], 'continuation_required')
        self.assertNotIn('failureLedger', record)
        self.assertTrue(native.check_journal(self.studio)['ok'])

    def test_runtime_continuation_does_not_clear_side_effect_uncertainty(self):
        self.invoke(['run-workflow-test'], NativeProcess(b'{"ok":true,"result":{"status":"needs-model-test-data"}}'))
        self.assertEqual(native.check_journal(self.studio)['assessment']['status'],'reconcile')

    def test_help_and_auth_only_claim_process_completion(self):
        for command in (["authenticate"], ["do-modify-node", "--help"]):
            rc, _, _ = self.invoke(command, NativeProcess(b'Administrative help'))
            self.assertEqual(rc, 0)
        for path in self.records():
            self.assertEqual(json.loads(path.read_text())["outcome"], "process_completed")

    def test_help_does_not_inherit_runtime_or_save_effects(self):
        for op in ('run-workflow-test', 'do-save-workflow'):
            self.assertEqual(native.effect_class([op, '--help']), 'inspection')

    def test_committed_record_cleanup_failure_does_not_repeat_or_fail_publication(self):
        target = self.case/'record.json'
        with patch.object(Path,'unlink',side_effect=OSError('cleanup')):
            native.write(target, {'status':'synthetic'})
        self.assertEqual(json.loads(target.read_text()), {'status':'synthetic'})

    def test_successful_runtime_still_requires_side_effect_reconciliation(self):
        self.assertEqual(self.invoke(["run-workflow-test"], NativeProcess(b'Workflow Test: PASSED\n'))[0], 0)
        guard = native.check_journal(self.studio)
        self.assertEqual(guard["assessment"]["status"], "reconcile")

    def test_successful_remote_save_is_recorded_without_automatic_repeat(self):
        rc, process, _ = self.invoke(["do-save-workflow"])
        self.assertEqual(rc, 0)
        process.assert_called_once()
        self.assertEqual(json.loads(self.records()[0].read_text())["sideEffectState"], "confirmed")
        self.assertTrue(native.check_journal(self.studio)["ok"])

    def test_three_read_failures_aggregate_without_manual_index_registration(self):
        for _ in range(3):
            self.invoke(["get-synthetic"], NativeProcess(b'{"ok":false}'))
        guard = native.check_journal(self.studio)
        self.assertEqual(guard["assessment"]["status"], "blocked")
        self.assertFalse((self.case / 'builder-control.json').exists())

    def test_postsave_failure_is_persisted_before_return(self):
        rc, _, _ = self.invoke(["do-save-workflow"], postcheck=lambda: {"errorCode":"POST_SAVE_QUALITY_FAILED"})
        self.assertEqual(rc, 2)
        outcome = json.loads(self.records()[0].read_text())
        self.assertEqual(outcome["reason"], "post_save_quality_failed")
        self.assertEqual(outcome["sideEffectState"], "possible")

    def test_disk_failure_before_start_prevents_native_call(self):
        factory = Mock()
        with patch.object(native.os, 'fsync', side_effect=OSError('disk')), self.assertRaises(OSError):
            native.execute(['do-modify-node'], ['never'], self.studio, popen=factory)
        factory.assert_not_called()
        self.assertFalse(native.check_journal(self.studio)["ok"])

    def test_disk_failure_after_native_leaves_unfinished_stop(self):
        real_write = native.write
        def write(path, data):
            if path.name == 'outcome.json':
                raise OSError('disk')
            return real_write(path, data)
        with patch.object(native, 'write', side_effect=write), self.assertRaises(OSError):
            self.invoke()
        self.assertEqual(native.check_journal(self.studio)["errorCode"], 'NATIVE_EXECUTION_UNFINISHED')

    def test_preexisting_lock_never_invokes_or_gets_removed(self):
        root = native.journal_root(self.studio, create=True)
        (root/'.execution-lock').mkdir()
        factory = Mock()
        with self.assertRaises(OSError):
            native.execute(['get-synthetic'], ['never'], self.studio, popen=factory)
        factory.assert_not_called()
        self.assertTrue((root/'.execution-lock').exists())

    def test_under_lock_preflight_rechecks_before_invocation(self):
        rc, factory, _ = self.invoke(preflight=lambda: {"ok":False,"errorCode":"STOP"})
        self.assertEqual(rc, 2)
        factory.assert_not_called()
        self.assertEqual(self.records(), [])

    def test_spawn_failure_is_recorded_and_does_not_retry(self):
        factory = Mock(side_effect=OSError('PRIVATE_EXCEPTION'))
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(native.execute(['get-synthetic'], ['never'], self.studio, popen=factory), 2)
        factory.assert_called_once()
        record = json.loads(self.records()[0].read_text())
        self.assertFalse(record['nativeStarted'])
        self.assertNotIn('PRIVATE_EXCEPTION', self.records()[0].read_text())

    def test_interrupt_is_recorded_as_unconfirmed_and_terminates_child(self):
        process = NativeProcess()
        process.wait = Mock(side_effect=[KeyboardInterrupt(), 0])
        process.terminate = Mock()
        self.assertEqual(self.invoke(['run-workflow-test'], process)[0], 2)
        process.terminate.assert_called_once()
        self.assertEqual(native.check_journal(self.studio)['assessment']['status'], 'reconcile')

    def test_capture_limit_is_bounded_and_unconfirmed(self):
        with patch.object(native, 'LIMIT', 8):
            capture = native.Capture()
            for _ in range(100):
                capture.add('long response')
            self.assertLessEqual(len(capture.text()), 8)
            self.assertEqual(native.classify(0,'{"ok":true}','','synthetic',capture.truncated)['outcome'], 'blocked')

    def test_missing_failure_ledger_is_invalid_not_a_pass(self):
        self.invoke(process=NativeProcess(b'unknown'))
        path = self.records()[0]
        record = json.loads(path.read_text());del record['failureLedger']
        path.write_text(json.dumps(record), encoding='utf-8')
        self.assertEqual(native.check_journal(self.studio)['errorCode'], 'NATIVE_JOURNAL_INVALID')

    def test_resolution_requires_pinned_independent_evidence_and_preserves_failure(self):
        self.invoke(process=NativeProcess(b'unknown'))
        path = self.records()[0]
        before = path.read_bytes()
        evidence = self.case/'technical-review.md';evidence.write_text('Synthetic readback evidence', encoding='utf-8')
        native.reconcile(self.studio,path.parent.name,evidence,'Technical reviewer','Verified supporting state')
        self.assertEqual(path.read_bytes(), before)
        self.assertTrue(native.check_journal(self.studio)['ok'])
        evidence.write_text('changed',encoding='utf-8')
        self.assertFalse(native.check_journal(self.studio)['ok'])

    def test_pending_attempt_requires_explicit_recovery_evidence(self):
        self.invoke()
        path = self.records()[0];path.unlink()
        evidence = self.case/'recovery.md';evidence.write_text('Synthetic stopped-process and state review',encoding='utf-8')
        self.assertFalse(native.check_journal(self.studio)['ok'])
        native.reconcile(self.studio,path.parent.name,evidence,'Technical reviewer','Reconciled interruption')
        self.assertEqual(json.loads(path.read_text())['reason'],'interrupted_execution_recovered')
        self.assertTrue(native.check_journal(self.studio)['ok'])
