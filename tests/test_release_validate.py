"""Candidate completeness checks, without recursively running another test suite."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('candidate_validation', Path(__file__).resolve().parents[1] / 'release/validate.py')
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)
prep_spec = importlib.util.spec_from_file_location('candidate_prepare_fixture', Path(__file__).resolve().parents[1] / 'release/prepare.py')
prepare = importlib.util.module_from_spec(prep_spec)
prep_spec.loader.exec_module(prepare)


class ReleaseValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'README.md').write_text('Synthetic.\n', encoding='utf-8')
        manifest = {'schemaVersion': '1.0', 'license': 'MIT', 'repository': None, 'files': [
            {'source': 'README.md', 'target': 'README.md', 'component': 'synthetic', 'sha256': check.audit.sha((self.root / 'README.md').read_bytes())}]}
        for name in ('source-versions.md', 'oracle-atlas-26d.md'):
            path = self.root / 'references' / name
            path.parent.mkdir(exist_ok=True)
            path.write_text('Authored public reference note; no vendor document.\n', encoding='utf-8')
            manifest['files'].append({'source': 'references/' + name, 'target': 'references/' + name,
                                      'component': 'synthetic', 'sha256': check.audit.sha(path.read_bytes())})
        self.candidate = self.root / 'project/local-setup/community-release/source'
        prepare.prepare(self.root, manifest, self.candidate)

    def test_clean_normalized_candidate_is_complete(self):
        _, digest = check.verify(self.candidate)
        self.assertEqual(len(digest), 64)

    def test_sensitive_control_metadata_cannot_be_resealed(self):
        path = self.candidate / 'release/community-files.json'
        receipt_path = self.candidate / 'CANDIDATE_MANIFEST.json'
        baseline = json.loads(path.read_text())
        receipt = json.loads(receipt_path.read_text())
        for key in ('unexpected', 'copyright'):
            with self.subTest(key=key):
                changed = {**baseline, key: {'client_' + 'secret': 'SYNTHETIC_NOT_A_REAL_CREDENTIAL_12345'}}
                path.write_text(json.dumps(changed), encoding='utf-8')
                receipt['candidateManifestSha256'] = check.audit.sha(path.read_bytes())
                receipt_path.write_text(json.dumps(receipt), encoding='utf-8')
                with self.assertRaises(ValueError):
                    check.verify(self.candidate)

    def test_unselected_customer_or_configuration_files_fail(self):
        p = self.candidate / 'env.properties'
        p.write_text('Synthetic extra file', encoding='utf-8')
        with self.assertRaises(ValueError):
            check.verify(self.candidate)

    def test_source_and_control_drift_fail(self):
        p = self.candidate / 'README.md'
        p.write_text('Changed', encoding='utf-8')
        with self.assertRaises(ValueError):
            check.verify(self.candidate)

    def test_incomplete_attempt_is_not_validated(self):
        (self.candidate / 'CANDIDATE_INCOMPLETE.json').write_text('{}', encoding='utf-8')
        with self.assertRaises(ValueError):
            check.verify(self.candidate)

    def test_receipt_cannot_claim_unknown_schema_or_publication_approval(self):
        path = self.candidate / 'CANDIDATE_MANIFEST.json'
        baseline = json.loads(path.read_text(encoding='utf-8'))
        for key, value in [('schemaVersion', 'unrecognized'), ('status', 'approved_for_publication'),
                           ('publicationAuthorized', True), ('sourceManifestCanonicalSha256', 'invented'),
                           ('unexpected', 'not allowed'), ('validation', 'all approved')]:
            with self.subTest(key=key):
                changed = {**baseline, key: value}
                path.write_text(json.dumps(changed), encoding='utf-8')
                with self.assertRaises(ValueError):
                    check.verify(self.candidate)

    def test_control_only_drift_invalidates_a_reviewed_control_snapshot(self):
        before = check.controls_digest(self.candidate)
        files_before = check.verify(self.candidate)[1]
        path = self.candidate / 'CANDIDATE_MANIFEST.json'
        receipt = json.loads(path.read_text(encoding='utf-8'))
        receipt['sourceManifestCanonicalSha256'] = '1' * 64
        path.write_text(json.dumps(receipt), encoding='utf-8')
        self.assertEqual(check.verify(self.candidate)[1], files_before)
        self.assertNotEqual(check.controls_digest(self.candidate), before)
        with self.assertRaises(ValueError):
            check.verify(self.candidate, expected_controls_digest=before)
        original_verify = check.verify

        def changed_before_verification(*args, **kwargs):
            receipt['sourceManifestCanonicalSha256'] = '2' * 64
            path.write_text(json.dumps(receipt), encoding='utf-8')
            return original_verify(*args, **kwargs)

        output = self.root / 'project/local-setup/community-release/report'
        with patch.object(check, 'verify', side_effect=changed_before_verification), \
                patch.object(check.subprocess, 'run', side_effect=AssertionError('Tests started on changed controls')):
            with self.assertRaisesRegex(ValueError, 'control bytes changed'):
                check.validate(self.candidate, [], output)
        self.assertFalse(output.exists())
