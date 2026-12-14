"""Create a fresh local draft candidate from pinned files; never publish or invoke packages."""
import argparse
import sys
if __name__ == '__main__':
    sys.dont_write_bytecode = True
import importlib.util
import json
from pathlib import Path

SPEC = importlib.util.spec_from_file_location('_release_audit', Path(__file__).with_name('audit.py'))
audit_module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit_module)
ROOT = Path(__file__).resolve().parents[1]


def prepare(root, manifest, output):
    root, output = Path(root).resolve(strict=True), Path(output).resolve()
    permitted = root / 'project/local-setup/community-release'
    if not output.is_relative_to(permitted) or output == permitted:
        raise ValueError('Use a fresh private community-release candidate directory')
    result = audit_module.audit(root, manifest)
    if not result['technicalReady']:
        raise ValueError('Resolve every technical inventory/content/link finding before draft staging')
    output.mkdir(parents=True, exist_ok=False)
    incomplete = output / 'CANDIDATE_INCOMPLETE.json'
    incomplete.write_text('{"status":"incomplete","publicationAuthorized":false}\n', encoding='utf-8')
    captured = {}
    images = {r['target'] for r in manifest.get('imageAssets', [])}
    for row in manifest['files']:
        source = audit_module.source_file(root, row['source'], reviewed_image=row['target'] in images)
        data = source.read_bytes()
        if audit_module.sha(data) != row['sha256']:
            raise ValueError('A selected source changed during candidate preparation')
        captured[source] = (data, row['target'] in images)
        target = output / row['target']
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as handle:
            if handle.write(data) != len(data):
                raise OSError('Short candidate write; retain incomplete attempt')
    for source, (data, image) in captured.items():
        if audit_module.source_file(root, source.relative_to(root).as_posix(), reviewed_image=image).read_bytes() != data:
            raise ValueError('A captured source changed; retain incomplete candidate and use a new path')
    # Public source tree can audit/restage itself without the development overlays.
    normalized = {key: manifest[key] for key in audit_module.MANIFEST_FIELDS - {'validationEvidence', 'files'} if key in manifest}
    normalized['files'] = [{key: row['target'] if key == 'source' else row[key]
                            for key in ('source', 'target', 'sha256', 'component')} for row in manifest['files']]
    normalized['publicationApproval'] = 'not_granted'
    normalized['status'] = 'draft_not_for_publication'
    for key in ('contentReview', 'provenanceReview', 'candidateValidation', 'installationValidation'):
        normalized[key] = 'pending'
    normalized.pop('validationEvidence', None)
    control = output / 'release/community-files.json'
    control.parent.mkdir(parents=True, exist_ok=True)
    with control.open('x', encoding='utf-8') as handle:
        handle.write(json.dumps(normalized, indent=2) + '\n')
    receipt = {'schemaVersion': '1.0', 'status': 'prepared_not_validated', 'publicationAuthorized': False,
               'sourceManifestCanonicalSha256': audit_module.sha(json.dumps(manifest, sort_keys=True).encode()),
               'candidateManifestSha256': audit_module.sha(control.read_bytes()),
               'files': {r['target']: r['sha256'] for r in manifest['files']},
               'validation': 'pending; source development results do not validate this candidate'}
    with (output / 'CANDIDATE_MANIFEST.json').open('x', encoding='utf-8') as handle:
        handle.write(json.dumps(receipt, indent=2) + '\n')
    incomplete.unlink()
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        source = args.manifest.resolve(strict=True)
        if not source.is_relative_to(ROOT / 'release') or source.suffix != '.json':
            raise ValueError('Use a release-local inventory')
        manifest = audit_module.load(source.read_bytes())
        receipt = prepare(ROOT, manifest, args.output)
        print(json.dumps({'status': receipt['status'], 'files': len(receipt['files']), 'publicationAuthorized': False}))
        return 0
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        print(json.dumps({'status': 'blocked', 'reason': 'Audit, path, changed source or candidate write failed; preserve incomplete output and inspect offline evidence',
                          'publicationAuthorized': False}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
