"""Synthetic versioned-distribution checks; no GitHub, Oracle or real approvals."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from release import audit, bundle, prepare, validate


class ReleaseBundleTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.private = self.root / 'project/local-setup/community-release'
        self.private.mkdir(parents=True)
        self.candidate = self.private / 'candidate'
        self.report = self.private / 'validation.json'
        self.output = self.private / 'bundle'
        self.version = {'schemaVersion': '1.0', 'product': 'hcm-ai-agent-authoring', 'version': '1.0.0'}
        self.source = self.root / 'source'
        self.source.mkdir()
        texts = {'README.md': 'The next proposed version is **1.0.0**.\nSynthetic source.\n', 'LICENSE': 'Synthetic license.\n',
                 'docs/releases.md': 'The next proposed framework version is **1.0.0**.\n',
                 'CHANGELOG.md': '## 1.0.0 — Planned, not released\n',
                 'THIRD_PARTY_NOTICES.md': 'Synthetic notices.\n',
                 'release/version.json': json.dumps(self.version)}
        rows = []
        for name, text in texts.items():
            path = self.source / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding='utf-8')
            rows.append({'source': name, 'target': name, 'sha256': audit.sha(path.read_bytes()), 'component': 'synthetic'})
        self.manifest = {'schemaVersion': '1.0', 'license': 'MIT', 'repository': None,
                         'expectedOfflineTests': 1, 'files': rows}
        # Prepare restricts output to the owning synthetic root; move a sealed tree afterwards.
        staged = self.source / 'project/local-setup/community-release/candidate'
        prepare.prepare(self.source, self.manifest, staged)
        staged.rename(self.candidate)
        self.write_report()

    def write_report(self):
        _, digest = validate.verify(self.candidate)
        controls = validate.controls_digest(self.candidate)
        self.evidence = {'status': 'pass', 'filesDigest': digest, 'controlsDigest': controls,
                         'candidateIdentityDigest': audit.sha(json.dumps({'files': digest, 'controls': controls}, sort_keys=True).encode()),
                         'publicationAuthorized': False, 'runtimes': [{'version': 'Python 3.12.14', 'exitCode': 0,
                          'status': 'pass', 'counts': {'testsRun': 1, 'failures': 0, 'errors': 0, 'skipped': 0}}]}
        self.save_report()

    def save_report(self):
        self.report.write_text(json.dumps(self.evidence), encoding='utf-8')

    def build(self, output=None):
        with patch.object(bundle, 'ROOT', self.root):
            return bundle.bundle(self.candidate, self.report, output or self.output)

    def test_only_selected_bytes_and_notices_are_archived(self):
        result = self.build()
        self.assertEqual(result['status'], 'prepared_not_published')
        self.assertFalse(result['publicationAuthorized'])
        self.assertFalse((self.output / 'BUNDLE_INCOMPLETE.json').exists())
        with zipfile.ZipFile(self.output / result['archive']) as archive:
            self.assertEqual(len(archive.namelist()), 8)
            self.assertIn('hcm-ai-agent-authoring/LICENSE', archive.namelist())
            self.assertEqual(archive.read('hcm-ai-agent-authoring/README.md'), (self.candidate / 'README.md').read_bytes())
        for line in (self.output / 'SHA256SUMS').read_text().splitlines():
            digest, name = line.split('  ')
            self.assertEqual(digest, audit.sha((self.output / name).read_bytes()))

    def test_same_snapshot_produces_same_bundle_bytes(self):
        self.build()
        other = self.private / 'another-bundle'
        self.build(other)
        for path in self.output.iterdir():
            self.assertEqual(path.read_bytes(), (other / path.name).read_bytes())

    def test_stale_or_approval_claiming_evidence_blocks_before_output(self):
        baseline = copy.deepcopy(self.evidence)
        for field, value in (('status', 'blocked'), ('filesDigest', '0' * 64), ('controlsDigest', '0' * 64),
                             ('candidateIdentityDigest', '0' * 64), ('publicationAuthorized', True)):
            with self.subTest(field=field):
                self.evidence = {**copy.deepcopy(baseline), field: value}
                self.save_report()
                with self.assertRaises(ValueError):
                    self.build()
                self.assertFalse(self.output.exists())

    def test_missing_failed_skipped_or_boolean_counts_are_not_passes(self):
        baseline = copy.deepcopy(self.evidence)
        for field, value in (('testsRun', 2), ('testsRun', True), ('failures', 1), ('errors', 1), ('skipped', 1)):
            with self.subTest(field=field, value=value):
                self.evidence = copy.deepcopy(baseline)
                self.evidence['runtimes'][0]['counts'][field] = value
                self.save_report()
                with self.assertRaises(ValueError):
                    self.build()
                self.assertFalse(self.output.exists())
        self.evidence = {**baseline, 'runtimes': []}
        self.save_report()
        with self.assertRaises(ValueError):
            self.build()

    def test_runtime_text_cannot_inject_private_content_into_notes(self):
        self.evidence['runtimes'][0]['version'] = 'Python 3.12.14\nUntrusted report content'
        self.save_report()
        with self.assertRaises(ValueError):
            self.build()
        self.assertFalse(self.output.exists())

    def test_changed_sources_block_and_existing_or_external_output_is_refused(self):
        self.build()
        with self.assertRaises(FileExistsError):
            self.build()
        with self.assertRaises(ValueError):
            self.build(self.root / 'external-output')
        (self.candidate / 'README.md').write_text('Changed source')
        with self.assertRaises(ValueError):
            self.build(self.private / 'changed')

    def test_invalid_version_is_rejected_after_resealed_synthetic_evidence(self):
        version = self.candidate / 'release/version.json'
        version.write_text(json.dumps({**self.version, 'version': '../other'}))
        manifest = audit.load((self.candidate / 'release/community-files.json').read_bytes())
        row = next(r for r in manifest['files'] if r['target'] == 'release/version.json')
        row['sha256'] = audit.sha(version.read_bytes())
        # Reseal explicitly as synthetic fixture evidence, not a production approval.
        prepared = self.private / 'resealed'
        with patch.object(prepare, 'ROOT', self.root):
            prepare.prepare(self.candidate, manifest, self.candidate / 'project/local-setup/community-release/resealed')
        (self.candidate / 'project/local-setup/community-release/resealed').rename(prepared)
        self.candidate = prepared
        self.write_report()
        with self.assertRaises(ValueError):
            self.build()
        self.assertFalse(self.output.exists())

    def test_resealed_stale_readme_version_is_blocked(self):
        readme = self.candidate / 'README.md'
        readme.write_text('The next proposed version is **0.9.0**.\n')
        manifest = audit.load((self.candidate / 'release/community-files.json').read_bytes())
        next(r for r in manifest['files'] if r['target'] == 'README.md')['sha256'] = audit.sha(readme.read_bytes())
        nested = self.candidate / 'project/local-setup/community-release/stale-version'
        prepare.prepare(self.candidate, manifest, nested)
        sealed = self.private / 'stale-version'
        nested.rename(sealed)
        self.candidate = sealed
        self.write_report()
        with self.assertRaisesRegex(ValueError, 'Planned version differs'):
            self.build()
        self.assertFalse(self.output.exists())

    def test_mutation_during_archive_creation_retains_incomplete_marker(self):
        original = zipfile.ZipFile.writestr
        changed = False
        def mutate(archive, *args, **kwargs):
            nonlocal changed
            result = original(archive, *args, **kwargs)
            if not changed:
                (self.candidate / 'README.md').write_text('Changed during bundle')
                changed = True
            return result
        with patch.object(zipfile.ZipFile, 'writestr', mutate), self.assertRaises(ValueError):
            self.build()
        self.assertTrue((self.output / 'BUNDLE_INCOMPLETE.json').exists())


if __name__ == '__main__':
    unittest.main()
