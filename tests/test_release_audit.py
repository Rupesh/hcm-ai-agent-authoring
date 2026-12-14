"""Synthetic release inventory controls; no package, service or publication operations."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import contextlib
import io
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('release_audit', Path(__file__).resolve().parents[1] / 'release/audit.py')
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)


class ReleaseAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.path = self.root / 'README.md'
        self.path.write_text('Synthetic public framework.\n', encoding='utf-8')
        self.manifest = {'schemaVersion': '1.0', 'license': 'MIT', 'repository': 'synthetic/repository',
                         'contentReview': 'approved', 'provenanceReview': 'approved',
                         'installationValidation': 'passed', 'candidateValidation': 'passed',
                         'publicationApproval': 'approved', 'files': []}
        self.refresh()

    def refresh(self):
        self.manifest['files'] = [{'source': 'README.md', 'target': 'README.md',
                                   'sha256': release.sha(self.path.read_bytes()), 'component': 'synthetic'}]

    def check(self):
        return release.audit(self.root, self.manifest)

    def test_clean_inventory_never_grants_publication(self):
        result = self.check()
        self.assertEqual(result['findings'], [])
        self.assertEqual(result['status'], 'ready_for_maintainer_review')
        self.assertFalse(result['publicationAuthorized'])

    def test_source_changes_and_pending_gates_block(self):
        self.path.write_text('Changed bytes', encoding='utf-8')
        self.assertIn('source-fingerprint-changed', {r['rule'] for r in self.check()['findings']})
        self.refresh()
        self.manifest['contentReview'] = 'pending'
        self.assertEqual(self.check()['status'], 'blocked')

    def test_packages_private_files_archives_and_traversal_rejected_before_read(self):
        for source in ('../fusion-ai-studio/file.py', 'fusion-ai-studio/file.py',
                       'references/how-do-i-use-ai-agent-studio.pdf', 'project/customer/case/state.json',
                       'core/auth/aistudio/env.properties', 'references/internal/seed.zip',
                       'evals/runs/internal/record.json', 'core/__pycache__/code.pyc',
                       'C:/private/file.py', 'core/../README.md'):
            with self.subTest(source=source):
                self.manifest['files'][0]['source'] = source
                with patch.object(Path, 'read_bytes', side_effect=AssertionError('Forbidden source was read')):
                    self.assertEqual(self.check()['status'], 'blocked')

    def test_findings_do_not_echo_sensitive_content(self):
        value = 'SYNTHETIC_VALUE_NOT_A_REAL_CREDENTIAL'
        self.path.write_text("password = '" + value + "'\n", encoding='utf-8')
        self.refresh()
        result = self.check()
        self.assertIn('credential-literal', {r['rule'] for r in result['findings']})
        self.assertNotIn(value, json.dumps(result))

    def test_duplicate_targets_and_case_collisions_block(self):
        row = dict(self.manifest['files'][0])
        row['target'] = 'readme.md'
        self.manifest['files'].append(row)
        self.assertEqual(self.check()['status'], 'blocked')

    def test_broken_local_link_and_historical_fixture_dependency_block(self):
        self.path.write_text('[Missing](docs/missing.md)\nFixture: evals/runs/old\n', encoding='utf-8')
        self.refresh()
        rules = {r['rule'] for r in self.check()['findings']}
        self.assertTrue({'missing-public-local-link', 'historical-fixture-reference'} <= rules)

    def test_reported_external_package_link_does_not_read_it(self):
        self.path.write_text('[Skill](../fusion-ai-studio/skill.md)\n', encoding='utf-8')
        self.refresh()
        result = self.check()
        self.assertEqual(result['findings'], [])
        self.assertEqual(len(result['externalPackageLinks']), 1)

    def test_duplicate_json_and_hidden_paths_fail_closed(self):
        release.allowed('release/public/.gitignore', source=True)
        release.allowed('.github/ISSUE_TEMPLATE/bug_report.yml')
        with self.assertRaises(ValueError):
            release.load(b'{"files":[],"files":[]}')
        for path in ('.git/config', 'core//hidden.py', 'core/.private.py'):
            with self.assertRaises(ValueError):
                release.allowed(path, source=True)

    def test_heading_fragments_and_same_document_links(self):
        self.path.write_text('# Public title\n[Here](#public-title)\n', encoding='utf-8')
        self.refresh()
        self.assertEqual(self.check()['findings'], [])
        self.path.write_text('# Public title\n[Broken](#absent-heading)\n', encoding='utf-8')
        self.refresh()
        self.assertIn('missing-public-local-anchor', {r['rule'] for r in self.check()['findings']})

    def test_exact_reviewed_exclusion_is_pinned_and_stales_on_edit(self):
        text = 'Excluded fixture folder: ' + 'evals/' + 'runs/synthetic'
        self.path.write_text(text + '\n', encoding='utf-8')
        self.refresh()
        evidence = self.root / 'release/classification.json'
        evidence.parent.mkdir()
        evidence.write_text('This is an exclusion-control fixture.', encoding='utf-8')
        self.manifest['scannerReviews'] = [{
            'target': 'README.md', 'rule': 'historical-fixture-reference', 'line': 1,
            'lineSha256': release.sha(text.encode()), 'reason': 'Synthetic control, not a dependency.',
            'evidence': {'path': 'release/classification.json', 'sha256': release.sha(evidence.read_bytes()),
                         'quote': 'This is an exclusion-control fixture.'}}]
        self.assertEqual(len(self.check()['reviewedMatches']), 1)
        self.assertEqual(self.check()['findings'], [])
        self.path.write_text(text + ' changed\n', encoding='utf-8')
        self.refresh()
        self.assertIn('stale-scanner-classification', {r['rule'] for r in self.check()['findings']})
        evidence.write_text('changed review', encoding='utf-8')
        with self.assertRaises(ValueError):
            self.check()

    def test_review_cannot_waive_credentials_or_missing_files(self):
        self.manifest['scannerReviews'] = [{'target': 'README.md', 'rule': 'credential-literal',
            'line': 1, 'lineSha256': '0' * 64, 'reason': 'Not allowed', 'evidence': {}}]
        with self.assertRaises(ValueError):
            self.check()

    def test_frozen_markdown_data_is_pinned_and_not_a_public_document(self):
        path = self.root / 'tests/fixtures/packet.md'
        path.parent.mkdir(parents=True)
        path.write_text('[Frozen source link](absent-source.md)\n', encoding='utf-8')
        row = {'source': 'tests/fixtures/packet.md', 'target': 'tests/fixtures/packet.md',
               'sha256': release.sha(path.read_bytes()), 'component': 'synthetic'}
        self.manifest['files'].append(row)
        self.manifest['literalDocuments'] = [{'target': row['target'], 'sha256': row['sha256'],
                                               'reason': 'Frozen literal comparison input.'}]
        self.assertEqual(self.check()['findings'], [])
        self.manifest['literalDocuments'][0]['sha256'] = '0' * 64
        self.assertIn('stale-literal-document', {r['rule'] for r in self.check()['findings']})
        self.manifest['literalDocuments'][0]['target'] = 'README.md'
        with self.assertRaises(ValueError):
            self.check()

    def test_windows_private_aliases_are_rejected_before_read(self):
        for source in ('docs/Reviews/private.md', 'docs/reviews./private.md', 'docs/reviews /private.md',
                       'evals/RUNS/private.json', 'core/AUTH/settings.json', 'PROJECT/customer/state.json',
                       'release/public/project/customer/state.json', 'templates/CON.md', 'schemas/COM1.json',
                       'docs/bad?.md', 'docs/bad\x01.md'):
            with self.subTest(source=source):
                self.manifest['files'][0]['source'] = source
                with patch.object(Path, 'read_bytes', side_effect=AssertionError('Private bytes were read')):
                    self.assertFalse(self.check()['technicalReady'])

    def test_canonical_source_and_evidence_exclusions_precede_read(self):
        root = self.root.resolve()
        public = root / 'docs/public.md'
        private = root / 'docs/reviews/private.md'
        private.parent.mkdir(parents=True)
        public.write_text('Synthetic public input', encoding='utf-8')
        private.write_text('Synthetic excluded input', encoding='utf-8')
        original = Path.resolve

        def canonical(path, *args, **kwargs):
            return private if path == public else original(path, *args, **kwargs)

        with patch.object(Path, 'resolve', canonical), patch.object(Path, 'read_bytes', side_effect=AssertionError('Excluded input read')):
            with self.assertRaises(ValueError):
                release.source_file(root, 'docs/public.md')
            self.manifest['scannerReviews'] = [{'target': 'README.md', 'rule': 'historical-fixture-reference',
                'line': 1, 'lineSha256': '0' * 64, 'reason': 'Synthetic control',
                'evidence': {'path': 'docs/public.md', 'sha256': '0' * 64, 'quote': 'Synthetic'}}]
            with self.assertRaises(ValueError):
                self.check()

    def test_smoke_reports_generic_scope_without_customer_state_claims(self):
        source = Path(__file__).resolve().parents[1] / 'evals/harbor/run.py'
        spec = importlib.util.spec_from_file_location('generic_smoke_review', source)
        smoke = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(smoke)
        output = self.root / 'smoke'
        output.mkdir()
        with patch.object(smoke, 'run_dir', return_value=output), contextlib.redirect_stdout(io.StringIO()):
            smoke.smoke()
        report = json.loads((output / 'summary.json').read_text(encoding='utf-8'))
        self.assertNotIn('bradford', report)
        self.assertIn('synthetic fixtures only', report['caseAccess'])
        self.assertEqual(report['hostPreflight']['localDocker'], 'not_used')
        self.assertEqual((report['modelRuns'], report['harborTrials']), (0, 0))


if __name__ == '__main__':
    unittest.main()
