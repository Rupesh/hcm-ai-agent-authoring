"""Independent-review findings NR-01..04; no Oracle processes or customer cases."""
import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import Mock, patch

from core import native_outcomes as native
from native_stub import NativeProcess
import test_native_outcomes as base


class NativeReviewRegressions(unittest.TestCase):
    def setUp(self):
        self.fixture = base.NativeOutcomeTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.studio = self.fixture.studio
        self.case = self.fixture.case

    def evidence(self):
        path = self.case/'review.md'
        path.write_text('Synthetic technical state and process evidence', encoding='utf-8')
        return path

    def test_nr01_unframed_or_malformed_controls_never_pass(self):
        samples = ['Preview of data:\n{"ok":true}',
                   '{"ok":true,"result":{"ok":"false"}}',
                   '{"ok":"false","result":{"status":"completed"}}',
                   '{"ok":true,"result":{"errorCount":"1"}}',
                   '{"ok":true,"result":{"status":"cancelled"}}',
                   '{"ok":true,"result":{"status":"running"}}',
                   '{"ok":true,"result":{"summary":{"failed":1,"passed":0}}}',
                   '{"ok":true,"result":{"summary":{"failed":1}}}']
        for text in samples:
            with self.subTest(text=text):
                self.assertNotEqual(native.classify(0,text,'','run-workflow-test')['outcome'],'pass')

    def test_nr01_contradictory_native_test_headings_preserve_failure(self):
        result = native.classify(0,'Workflow Test: PASSED\nWorkflow Test: FAILED\n','','run-workflow-test')
        self.assertEqual(result['outcome'],'fail')

    def test_nr01_framed_auth_prefix_still_works_and_payload_is_not_control(self):
        text = '[aistudio-auth] Synthetic login status\n{"ok":true,"result":{"payload":{"ok":false}}}'
        self.assertEqual(native.classify(0,text,'','get-synthetic')['outcome'],'pass')

    def test_nr02_kill_is_followed_by_exit_confirmation(self):
        process = NativeProcess()
        process.wait = Mock(side_effect=[KeyboardInterrupt(), subprocess.TimeoutExpired('synthetic',5), -9])
        process.kill = Mock()
        self.assertEqual(self.fixture.invoke(['run-workflow-test'],process)[0],2)
        process.kill.assert_called_once()
        self.assertEqual(process.wait.call_count,3)
        self.assertFalse((native.journal_root(self.studio)/'.execution-lock').exists())
        record = json.loads(self.fixture.records()[0].read_text())
        self.assertEqual(record['localProcessState'],'exited')

    def test_nr02_unconfirmed_exit_retains_lock_and_blocks_another_native_call(self):
        process = NativeProcess()
        process.wait = Mock(side_effect=[KeyboardInterrupt(), subprocess.TimeoutExpired('synthetic',5), subprocess.TimeoutExpired('synthetic',5)])
        self.assertEqual(self.fixture.invoke(['run-workflow-test'],process)[0],2)
        root = native.journal_root(self.studio)
        self.assertTrue((root/'.execution-lock').exists())
        self.assertEqual(native.check_journal(self.studio)['errorCode'],'NATIVE_EXECUTION_UNFINISHED')
        next_process = Mock()
        with self.assertRaises(OSError):
            native.execute(['get-different-readback'],['never'],self.studio,popen=next_process)
        next_process.assert_not_called()

    def test_nr02_unconfirmed_launch_retains_lock(self):
        factory = Mock(side_effect=KeyboardInterrupt())
        import contextlib, io
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(native.execute(['run-workflow-test'],['never'],self.studio,popen=factory),2)
        self.assertTrue((native.journal_root(self.studio)/'.execution-lock').exists())

    def test_nr02_removing_lock_does_not_clear_unconfirmed_process_record(self):
        process = NativeProcess()
        process.wait = Mock(side_effect=[KeyboardInterrupt(), subprocess.TimeoutExpired('synthetic',5), subprocess.TimeoutExpired('synthetic',5)])
        self.fixture.invoke(['run-workflow-test'],process)
        (native.journal_root(self.studio)/'.execution-lock').rmdir()
        rc,factory,_ = self.fixture.invoke(['authenticate'])
        self.assertEqual(rc,2)
        factory.assert_not_called()

    def test_nr02_incomplete_output_drain_retains_lock(self):
        thread = Mock()
        thread.is_alive.return_value = True
        with patch.object(native.threading,'Thread',return_value=thread):
            self.assertEqual(self.fixture.invoke()[0],2)
        self.assertTrue((native.journal_root(self.studio)/'.execution-lock').exists())
        self.assertTrue(all(call.kwargs.get('timeout') == native.PIPE_DRAIN_TIMEOUT for call in thread.join.call_args_list))

    def test_nr02_removing_lock_does_not_clear_unconfirmed_drain(self):
        thread = Mock()
        thread.is_alive.return_value = True
        with patch.object(native.threading,'Thread',return_value=thread):
            self.fixture.invoke(['get-synthetic'])
        record = json.loads(self.fixture.records()[0].read_text())
        self.assertEqual(record['localProcessState'],'unconfirmed')
        (native.journal_root(self.studio)/'.execution-lock').rmdir()
        rc,factory,_ = self.fixture.invoke(['authenticate'])
        self.assertEqual(rc,2)
        factory.assert_not_called()

    def test_nr03_reconciliation_owns_mutex_during_evidence_transaction(self):
        self.fixture.invoke(process=NativeProcess(b'unknown'))
        path = self.fixture.records()[0]
        lock = native.journal_root(self.studio)/'.execution-lock'
        evidence = self.evidence()
        original = native.read
        def read(record):
            if record.name == 'started.json':
                self.assertTrue(lock.exists())
                with self.assertRaises(FileExistsError):
                    lock.mkdir()
            return original(record)
        with patch.object(native,'read',side_effect=read):
            native.reconcile(self.studio,path.parent.name,evidence,'Technical reviewer','State reconciled')
        self.assertTrue((path.parent/'resolution.json').exists())
        self.assertFalse(lock.exists())

    def test_nr03_existing_mutex_prevents_resolution_and_is_not_removed(self):
        self.fixture.invoke(process=NativeProcess(b'unknown'))
        path = self.fixture.records()[0]
        lock = native.journal_root(self.studio)/'.execution-lock'
        lock.mkdir()
        with self.assertRaises(OSError):
            native.reconcile(self.studio,path.parent.name,self.evidence(),'Technical reviewer','State reconciled')
        self.assertTrue(lock.exists())
        self.assertFalse((path.parent/'resolution.json').exists())

    def test_nr04_corrupt_success_fields_fail_closed(self):
        self.fixture.invoke(['get-synthetic'])
        path = self.fixture.records()[0]
        original = json.loads(path.read_text())
        corruptions = [('schemaVersion','999'),('nativeReturnCode',17),('nativeReturnCode',True),
                       ('sideEffectState',None),('nativeStarted',False),('durationMs',-1),
                       ('durationMs',True),('finishedAtUtc','yesterday'),('reason',None),
                       ('localProcessState','unconfirmed')]
        for field,value in corruptions:
            with self.subTest(field=field,value=value):
                record = dict(original)
                if value is None:
                    del record[field]
                else:
                    record[field] = value
                path.write_text(json.dumps(record),encoding='utf-8')
                self.assertFalse(native.check_journal(self.studio)['ok'])

    def test_nr04_unsupported_start_version_is_not_hidden_by_refingerprint(self):
        self.fixture.invoke(['get-synthetic'])
        path = self.fixture.records()[0]
        start = path.parent/'started.json'
        value = json.loads(start.read_text());value['schemaVersion']='999'
        start.write_text(json.dumps(value),encoding='utf-8')
        record = json.loads(path.read_text());record['startedSha256']=native.sha(start)
        path.write_text(json.dumps(record),encoding='utf-8')
        self.assertFalse(native.check_journal(self.studio)['ok'])

    def test_nr04_resolution_does_not_hide_corrupt_terminal_record(self):
        self.fixture.invoke(process=NativeProcess(b'unknown'))
        path = self.fixture.records()[0]
        native.reconcile(self.studio,path.parent.name,self.evidence(),'Technical reviewer','State reconciled')
        record = json.loads(path.read_text());record['schemaVersion']='999'
        path.write_text(json.dumps(record),encoding='utf-8')
        resolution_path=path.parent/'resolution.json'
        resolution=json.loads(resolution_path.read_text());resolution['outcomeSha256']=native.sha(path)
        resolution_path.write_text(json.dumps(resolution),encoding='utf-8')
        self.assertFalse(native.check_journal(self.studio)['ok'])
