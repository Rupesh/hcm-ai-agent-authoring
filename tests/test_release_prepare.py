"""Local candidate staging controls using synthetic source trees."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('release_prepare', Path(__file__).resolve().parents[1] / 'release/prepare.py')
stage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stage)


class ReleasePrepareTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'README.md').write_text('Synthetic public source.\n', encoding='utf-8')
        self.manifest = {'schemaVersion': '1.0', 'license': 'MIT', 'repository': None,
                         'contentReview': 'pending', 'provenanceReview': 'pending',
                         'installationValidation': 'pending', 'candidateValidation': 'pending',
                         'publicationApproval': 'not_granted', 'files': [
                             {'source': 'README.md', 'target': 'README.md', 'component': 'synthetic',
                              'sha256': stage.audit_module.sha((self.root / 'README.md').read_bytes())}]}
        self.output = self.root / 'project/local-setup/community-release/candidate'

    def test_pending_publication_does_not_block_local_draft_or_grant_authority(self):
        self.manifest.update(candidateValidation='passed', installationValidation='passed',
                             contentReview='approved', provenanceReview='approved', validationEvidence={'old': 'evidence'})
        receipt = stage.prepare(self.root, self.manifest, self.output)
        self.assertFalse(receipt['publicationAuthorized'])
        self.assertEqual(receipt['status'], 'prepared_not_validated')
        self.assertFalse((self.output / 'CANDIDATE_INCOMPLETE.json').exists())
        normalized = json.loads((self.output / 'release/community-files.json').read_text())
        self.assertEqual(normalized['files'][0]['source'], 'README.md')
        for key in ('contentReview', 'provenanceReview', 'candidateValidation', 'installationValidation'):
            self.assertEqual(normalized[key], 'pending')
        self.assertNotIn('validationEvidence', normalized)
        self.assertEqual(self.manifest['candidateValidation'], 'passed')
        self.assertTrue(stage.audit_module.audit(self.output, normalized)['technicalReady'])

    def test_never_overwrites_an_existing_candidate(self):
        stage.prepare(self.root, self.manifest, self.output)
        before = (self.output / 'README.md').read_bytes()
        with self.assertRaises(FileExistsError):
            stage.prepare(self.root, self.manifest, self.output)
        self.assertEqual((self.output / 'README.md').read_bytes(), before)

    def test_unknown_and_sensitive_control_metadata_never_staged(self):
        baseline = json.loads(json.dumps(self.manifest))
        for location in ('unknown', 'copyright', 'component', 'validationEvidence'):
            with self.subTest(location=location):
                self.manifest = json.loads(json.dumps(baseline))
                sensitive = {'client_' + 'secret': 'SYNTHETIC_NOT_A_REAL_CREDENTIAL_12345'}
                if location == 'unknown':
                    self.manifest['unexpected'] = sensitive
                elif location == 'component':
                    self.manifest['files'][0]['component'] = json.dumps(sensitive)
                else:
                    self.manifest[location] = sensitive if location == 'validationEvidence' else json.dumps(sensitive)
                with self.assertRaises(ValueError):
                    stage.prepare(self.root, self.manifest, self.output)
                self.assertFalse(self.output.exists())

    def test_technical_failure_and_external_output_rejected(self):
        self.manifest['files'][0]['sha256'] = '0' * 64
        with self.assertRaises(ValueError):
            stage.prepare(self.root, self.manifest, self.output)
        self.assertFalse(self.output.exists())
        with self.assertRaises(ValueError):
            stage.prepare(self.root, self.manifest, self.root / 'outside')

    def test_changed_source_after_audit_leaves_incomplete_marker(self):
        original = stage.audit_module.audit

        def changed(*args):
            result = original(*args)
            (self.root / 'README.md').write_text('changed after audit', encoding='utf-8')
            return result

        with patch.object(stage.audit_module, 'audit', side_effect=changed):
            with self.assertRaises(ValueError):
                stage.prepare(self.root, self.manifest, self.output)
        self.assertTrue((self.output / 'CANDIDATE_INCOMPLETE.json').exists())
        self.assertFalse((self.output / 'CANDIDATE_MANIFEST.json').exists())

    def test_reserved_control_file_cannot_be_replaced_by_source(self):
        # The root source allowlist rejects candidate-control filenames.
        self.manifest['files'][0]['target'] = 'CANDIDATE_MANIFEST.json'
        with self.assertRaises(ValueError):
            stage.prepare(self.root, self.manifest, self.output)
