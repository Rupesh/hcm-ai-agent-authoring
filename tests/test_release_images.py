"""Reviewed image admission regressions; synthetic PNGs, no private inputs."""
import copy
import importlib.util
import json
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch
import zlib

ROOT = Path(__file__).resolve().parents[1]
def module(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'release' / file)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj
audit = module('image_audit_tests', 'audit.py')
prepare = module('image_prepare_tests', 'prepare.py')
validate = module('image_validate_tests', 'validate.py')


def chunk(kind, data):
    return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)


def png(extra=b'', width=1, raster=None):
    header = struct.pack('>IIBBBBB', width, 1, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', header) + extra
            + chunk(b'IDAT', zlib.compress(b'\x00\x00\x00\x00' if raster is None else raster)) + chunk(b'IEND', b''))


class ReviewedImageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.target = 'docs/images/architecture.png'
        self.image = self.root / self.target
        self.image.parent.mkdir(parents=True)
        self.image.write_bytes(png())
        review = self.root / 'release/image-review.json'
        review.parent.mkdir()
        self.statement = 'SYNTHETIC-IMAGE-REVIEW: inspected synthetic architecture fixture.'
        review.write_text(json.dumps({'schemaVersion': '1.0', 'scope': 'Synthetic image review fixture',
                                     'images': [{'id': 'SYNTHETIC-001', 'target': self.target,
                                                 'sha256': audit.sha(self.image.read_bytes()), 'width': 1, 'height': 1,
                                                 'reviewer': 'Synthetic test reviewer', 'statement': self.statement}],
                                     'publicationAuthorized': False}), encoding='utf-8')
        self.manifest = {'schemaVersion': '1.0', 'license': 'MIT', 'repository': None,
                         'files': [], 'imageAssets': [{
                             'target': self.target, 'sha256': audit.sha(self.image.read_bytes()), 'width': 1, 'height': 1,
                             'review': {'status': 'reviewed', 'reviewer': 'Synthetic test reviewer', 'evidence': {
                                 'path': 'release/image-review.json', 'sha256': audit.sha(review.read_bytes()),
                                 'quote': 'SYNTHETIC-IMAGE-REVIEW: inspected synthetic architecture fixture.'}}}]}
        for name in ('README.md',):
            (self.root / name).write_text('![Architecture](docs/images/architecture.png)\n', encoding='utf-8')
        for name in ('README.md', self.target, 'release/image-review.json'):
            self.manifest['files'].append({'source': name, 'target': name,
                                          'sha256': audit.sha((self.root / name).read_bytes()), 'component': 'synthetic'})

    def update_image(self, data, renew_review=True):
        self.image.write_bytes(data)
        digest = audit.sha(data)
        self.manifest['imageAssets'][0]['sha256'] = digest
        next(r for r in self.manifest['files'] if r['target'] == self.target)['sha256'] = digest
        if renew_review:
            p = self.root / 'release/image-review.json'
            record = json.loads(p.read_text())
            record['images'][0]['sha256'] = digest
            p.write_text(json.dumps(record), encoding='utf-8')
            self.manifest['imageAssets'][0]['review']['evidence']['sha256'] = audit.sha(p.read_bytes())
            next(r for r in self.manifest['files'] if r['target'] == 'release/image-review.json')['sha256'] = audit.sha(p.read_bytes())

    def test_rehashed_image_cannot_reuse_old_visual_review(self):
        self.update_image(png(extra=chunk(b'caBX', b'Changed valid image')), renew_review=False)
        with self.assertRaisesRegex(ValueError, 'stale'):
            audit.audit(self.root, self.manifest)
        out = self.root / 'project/local-setup/community-release/candidate'
        with self.assertRaises(ValueError): prepare.prepare(self.root, self.manifest, out)
        self.assertFalse(out.exists())

    def test_optional_color_chunks_are_explicitly_unsupported(self):
        for kind, payload in ((b'sRGB', b'\x00' * 20), (b'gAMA', b'123'), (b'pHYs', b'x' * 14),
                              (b'sRGB', b'\x00'), (b'gAMA', struct.pack('>I', 45455))):
            with self.subTest(kind=kind):
                self.update_image(png(extra=chunk(kind, payload)))
                self.assertFalse(audit.audit(self.root, self.manifest)['technicalReady'])

    def test_common_encoded_sensitive_metadata_is_rejected(self):
        key = 'client_' + 'secret'
        value = 'SYNTHETIC_NOT_A_REAL_CREDENTIAL'
        assignment = key + '="' + value + '"'
        escaped = json.dumps({key: value}).replace(key, r'client_\u0073ecret')
        payloads = [escaped.encode(), json.dumps(assignment).encode(), json.dumps(json.dumps(assignment)).encode()]
        payloads += [assignment.encode(enc) for enc in ('utf-16', 'utf-16-le', 'utf-16-be')]
        for payload in payloads:
            with self.subTest(payloadSize=len(payload)):
                self.update_image(png(extra=chunk(b'caBX', payload)))
                result = audit.audit(self.root, self.manifest)
                self.assertFalse(result['technicalReady'])
                self.assertNotIn(value, json.dumps(result))

    def test_chunk_count_and_metadata_budgets_fail_closed(self):
        for payload in (png(extra=chunk(b'caBX', b'') * 1024),
                        png(extra=chunk(b'caBX', b'x' * (256 * 1024 + 1)))):
            self.update_image(payload)
            self.assertFalse(audit.audit(self.root, self.manifest)['technicalReady'])

    def test_reviewed_png_stages_and_verifies_exact_bytes(self):
        self.assertTrue(audit.audit(self.root, self.manifest)['technicalReady'])
        out = self.root / 'project/local-setup/community-release/candidate'
        prepare.prepare(self.root, self.manifest, out)
        validate.verify(out)
        self.assertEqual((out / self.target).read_bytes(), self.image.read_bytes())

    def test_undeclared_png_and_other_binaries_rejected_before_reads(self):
        self.manifest.pop('imageAssets')
        self.manifest['files'] = [self.manifest['files'][1]]
        with patch.object(Path, 'read_bytes', side_effect=AssertionError('Undeclared binary read')):
            self.assertFalse(audit.audit(self.root, self.manifest)['technicalReady'])
        for name in ('docs/images/unreviewed.svg', 'references/internal/seed.png',
                     'docs/reviews/private.png', 'fusion-ai-studio/asset.png', 'project/customer/asset.png'):
            with self.subTest(name=name), self.assertRaises(ValueError):
                audit.allowed(name, source=True, reviewed_image=True)

    def test_missing_stale_or_unreviewed_evidence_blocks(self):
        baseline = copy.deepcopy(self.manifest)
        for change in ('status', 'evidence', 'fingerprint', 'unknown'):
            with self.subTest(change=change):
                self.manifest = copy.deepcopy(baseline)
                image = self.manifest['imageAssets'][0]
                if change == 'status': image['review']['status'] = 'pending'
                if change == 'evidence': image['review']['evidence']['quote'] = 'Not in evidence'
                if change == 'fingerprint': image['review']['evidence']['sha256'] = '0' * 64
                if change == 'unknown': image['override'] = True
                with self.assertRaises(ValueError): audit.audit(self.root, self.manifest)

    def test_image_hash_dimensions_and_unselected_declaration_block(self):
        baseline = copy.deepcopy(self.manifest)
        for change in ('hash', 'dimensions', 'unselected'):
            with self.subTest(change=change):
                self.manifest = copy.deepcopy(baseline)
                if change == 'hash': self.manifest['imageAssets'][0]['sha256'] = '0' * 64
                if change == 'dimensions': self.manifest['imageAssets'][0]['width'] = 2
                if change == 'unselected': self.manifest['files'] = [r for r in self.manifest['files'] if r['target'] != self.target]
                if change in ('hash', 'dimensions'):
                    with self.assertRaises(ValueError): audit.audit(self.root, self.manifest)
                else:
                    self.assertFalse(audit.audit(self.root, self.manifest)['technicalReady'])

    def test_corrupt_disguised_appended_or_excessive_png_rejected(self):
        for data in (b'<svg/>', png()[:-1], png() + b'appended', png(width=8193),
                     png(raster=b'\x00' * 5000), png(extra=chunk(b'tEXt', b'Hidden metadata')),
                     png()[:-4] + b'xxxx'):
            with self.subTest(size=len(data)):
                self.update_image(data)
                self.assertFalse(audit.audit(self.root, self.manifest)['technicalReady'])

    def test_provenance_metadata_is_preserved_but_sensitive_text_is_blocked(self):
        self.update_image(png(extra=chunk(b'caBX', b'Synthetic provenance')))
        self.assertTrue(audit.audit(self.root, self.manifest)['technicalReady'])
        secret = b'client_' + b'secret="SYNTHETIC_NOT_A_REAL_CREDENTIAL"'
        self.update_image(png(extra=chunk(b'caBX', secret)))
        result = audit.audit(self.root, self.manifest)
        self.assertFalse(result['technicalReady'])
        self.assertNotIn('SYNTHETIC_NOT_A_REAL_CREDENTIAL', json.dumps(result))

    def test_private_evidence_and_png_as_evidence_rejected_before_reads(self):
        for name in ('docs/Reviews/private.md', self.target):
            with self.subTest(name=name):
                self.manifest['imageAssets'][0]['review']['evidence']['path'] = name
                with patch.object(Path, 'read_bytes', side_effect=AssertionError('Forbidden evidence read')):
                    with self.assertRaises(ValueError): audit.audit(self.root, self.manifest)

    def test_changed_png_after_staging_invalidates_candidate(self):
        out = self.root / 'project/local-setup/community-release/candidate'
        prepare.prepare(self.root, self.manifest, out)
        (out / self.target).write_bytes(png(extra=chunk(b'caBX', b'Changed image')))
        with self.assertRaises(ValueError): validate.verify(out)
