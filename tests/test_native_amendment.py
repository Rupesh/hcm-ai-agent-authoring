"""Recovery from an accidentally overwritten evidence file; no native service calls."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock
from core import native_outcomes as native
from native_stub import NativeProcess

class AmendmentTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup)
        self.case=Path(temp.name);self.studio=self.case/'studio';self.studio.mkdir()
        (self.case/'readiness.json').write_text('{"artifactProfile":"workflow"}')
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            native.execute(['do-modify-node'],['not-executed'],self.studio,popen=Mock(return_value=NativeProcess()))
        self.directory=next(native.journal_root(self.studio).glob('*/outcome.json')).parent
        self.original=self.case/'evidence.txt';self.original.write_text('original independent evidence')
        native.reconcile(self.studio,self.directory.name,self.original,'Reviewer','Verified original artifact')
        self.resolution=(self.directory/'resolution.json').read_bytes()
        self.outcome=(self.directory/'outcome.json').read_bytes()
        self.original.write_text('accidental filename reuse')
        self.corrected=self.case/'distinct-correction.txt';self.corrected.write_text('Reviewed overwrite, original receipt and current state; no native effects')
    def amend(self):
        native.amend_reconciliation(self.studio,self.directory.name,self.corrected,'Technical reviewer','Reviewed independent evidence after accidental overwrite; preserve original records')
    def test_explicit_amendment_restores_review_without_erasing_history(self):
        self.assertFalse(native.check_journal(self.studio)['ok']);self.amend()
        self.assertTrue(native.check_journal(self.studio)['ok'])
        self.assertEqual((self.directory/'resolution.json').read_bytes(),self.resolution)
        self.assertEqual((self.directory/'outcome.json').read_bytes(),self.outcome)
    def test_changed_corrected_evidence_stops(self):
        self.amend();self.corrected.write_text('changed');self.assertFalse(native.check_journal(self.studio)['ok'])
    def test_changed_original_resolution_stops(self):
        self.amend();(self.directory/'resolution.json').write_bytes(self.resolution+b' ')
        self.assertFalse(native.check_journal(self.studio)['ok'])
    def test_changed_original_outcome_cannot_be_amended(self):
        (self.directory/'outcome.json').write_bytes(self.outcome+b' ')
        with self.assertRaises(ValueError):self.amend()
    def test_missing_original_resolution_cannot_be_amended(self):
        (self.directory/'resolution.json').unlink()
        with self.assertRaises(ValueError):self.amend()
    def test_orphan_amendment_stops(self):
        self.amend();(self.directory/'resolution.json').unlink()
        self.assertFalse(native.check_journal(self.studio)['ok'])
    def test_amendment_requires_exclusive_lock_and_cannot_replace_itself(self):
        lock=native.journal_root(self.studio)/'.execution-lock';lock.mkdir()
        with self.assertRaises(FileExistsError):self.amend()
        lock.rmdir();self.amend()
        before=(self.directory/'resolution-amendment.json').read_bytes()
        with self.assertRaises(ValueError):self.amend()
        self.assertEqual((self.directory/'resolution-amendment.json').read_bytes(),before)
    def test_journal_local_evidence_is_rejected(self):
        self.corrected=self.directory/'outcome.json'
        with self.assertRaises(ValueError):self.amend()
