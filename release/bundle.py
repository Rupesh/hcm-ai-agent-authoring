"""Prepare a versioned, checksummed local distribution from validated selected bytes.

Never creates a Git tag/release, uploads content, invokes Oracle or grants approval.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile

if __name__ == '__main__':
    sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from release import audit, validate


def bundle(candidate, report, output):
    candidate, report, output = (Path(p).resolve() for p in (candidate, report, output))
    private = ROOT / 'project/local-setup/community-release'
    if (any(not p.is_relative_to(private) or p == private for p in (candidate, report, output))
            or output.is_relative_to(candidate) or report.is_relative_to(candidate)):
        raise ValueError('Use private candidate, external validation report and fresh external bundle paths')
    manifest, digest = validate.verify(candidate)
    controls = validate.controls_digest(candidate)
    identity = audit.sha(json.dumps({'files': digest, 'controls': controls}, sort_keys=True).encode())
    raw_report = report.read_bytes()
    evidence = audit.load(raw_report)
    if (not isinstance(evidence, dict) or evidence.get('status') != 'pass'
            or evidence.get('filesDigest') != digest or evidence.get('controlsDigest') != controls
            or evidence.get('candidateIdentityDigest') != identity
            or evidence.get('publicationAuthorized') is not False):
        raise ValueError('Require passing offline evidence for these exact source and control bytes')
    expected_tests = manifest.get('expectedOfflineTests')
    runtimes = evidence.get('runtimes')
    if type(expected_tests) is not int or expected_tests < 1 or not isinstance(runtimes, list) or not runtimes:
        raise ValueError('Missing test denominator or runtime evidence')
    observed = []
    for runtime in runtimes:
        if not isinstance(runtime, dict):
            raise ValueError('Invalid runtime evidence')
        counts = runtime.get('counts')
        version = runtime.get('version')
        if (runtime.get('status') != 'pass' or type(runtime.get('exitCode')) is not int
                or runtime['exitCode'] != 0 or not isinstance(version, str)
                or not re.fullmatch(r'Python [0-9]{1,2}\.[0-9]{1,2}\.[0-9]{1,3}', version)
                or not isinstance(counts, dict)
                or any(type(counts.get(k)) is not int for k in ('testsRun', 'failures', 'errors', 'skipped'))
                or counts['testsRun'] != expected_tests
                or any(counts[k] != 0 for k in ('failures', 'errors', 'skipped'))):
            raise ValueError('Incomplete, failed or invalid runtime evidence')
        observed.append({'version': version, **{k: counts[k] for k in ('testsRun', 'failures', 'errors', 'skipped')}})
    selected = {row['target']: row['sha256'] for row in manifest['files']}
    if not {'release/version.json', 'LICENSE', 'THIRD_PARTY_NOTICES.md'} <= selected.keys():
        raise ValueError('Version and license/third-party notices must be selected')
    version = audit.load((candidate / 'release/version.json').read_bytes())
    if (not isinstance(version, dict) or set(version) != {'schemaVersion', 'product', 'version'}
            or version['schemaVersion'] != '1.0' or version['product'] != 'hcm-ai-agent-authoring'
            or not isinstance(version['version'], str)
            or not re.fullmatch(r'(?:0|[1-9][0-9]{0,8})(?:\.(?:0|[1-9][0-9]{0,8})){2}', version['version'])):
        raise ValueError('Invalid release version metadata')
    version_views = {
        'README.md': r'(?m)^The (?:next proposed|current released) version is \*\*([0-9]+\.[0-9]+\.[0-9]+)\*\*',
        'docs/releases.md': r'(?m)^The (?:next proposed|current released) framework version is \*\*([0-9]+\.[0-9]+\.[0-9]+)\*\*',
        'CHANGELOG.md': r'(?m)^## ([0-9]+\.[0-9]+\.[0-9]+) — (?:Planned, not released|[0-9]{4}-[0-9]{2}-[0-9]{2})\r?$',
    }
    for name, pattern in version_views.items():
        found = re.findall(pattern, (candidate / name).read_text(encoding='utf-8')) if name in selected else []
        compatible = (found and found[0] == version['version'] and len(found) == len(set(found))
                      and (name == 'CHANGELOG.md' or found == [version['version']]))
        if not compatible:
            raise ValueError('Planned version differs across metadata, README, release guide or changelog')
    selected.update({name: audit.sha((candidate / name).read_bytes()) for name in validate.CONTROLS})
    output.mkdir(parents=True, exist_ok=False)
    marker = output / 'BUNDLE_INCOMPLETE.json'
    marker.write_text('{"status":"incomplete","publicationAuthorized":false}\n', encoding='utf-8')
    archive = output / ('hcm-ai-agent-authoring-v' + version['version'] + '.zip')
    prefix = 'hcm-ai-agent-authoring/'
    with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zipped:
        for name in sorted(selected):
            data = (candidate / name).read_bytes()
            if audit.sha(data) != selected[name]:
                raise ValueError('Candidate changed while bundling; retain incomplete output')
            entry = zipfile.ZipInfo(prefix + name, date_time=(1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            entry.compress_type = zipfile.ZIP_DEFLATED
            zipped.writestr(entry, data, compresslevel=9)
    with zipfile.ZipFile(archive) as zipped:
        if (len(zipped.namelist()) != len(selected)
                or set(zipped.namelist()) != {prefix + name for name in selected}
                or any(audit.sha(zipped.read(prefix + name)) != value for name, value in selected.items())):
            raise ValueError('Archive verification failed; retain incomplete output')
    validate.verify(candidate, expected_controls_digest=controls)
    if report.read_bytes() != raw_report:
        raise ValueError('Validation report changed during bundling')
    result = {'schemaVersion': '1.0', 'status': 'prepared_not_published', 'version': version['version'],
              'archive': archive.name, 'archiveSha256': audit.sha(archive.read_bytes()),
              'files': len(selected), 'filesDigest': digest, 'controlsDigest': controls,
              'candidateIdentityDigest': identity, 'validationEvidenceSha256': audit.sha(raw_report),
              'runtimes': observed, 'publicationAuthorized': False}
    (output / 'BUNDLE_MANIFEST.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    rows = '\n'.join('- ' + r['version'] + ': ' + str(r['testsRun']) + ' tests; zero failures/errors/skips.' for r in observed)
    notes = ('# HCM AI Agent authoring v' + version['version'] + ' — release candidate\n\n'
             'Prepared locally; no tag, GitHub Release, publication or production deployment is authorized.\n\n'
             '## Distribution\n\nExtract ' + archive.name + ' to obtain hcm-ai-agent-authoring/. '
             'Obtain FSCR and fusion-ai-studio separately as read-only siblings. '
             'No Oracle package, private project, connection settings or credential store is included. '
             'Keep the bundled LICENSE and THIRD_PARTY_NOTICES.md.\n\n'
             '## Offline validation\n\n' + rows + '\n\nSource files digest: ' + digest + '\n\n'
             'See BUNDLE_MANIFEST.json for exact source/control/evidence fingerprints. '
             'These are declared offline results, not authenticated human approval or native ATLAS acceptance.\n\n'
             '## Integrity\n\nVerify SHA256SUMS before extraction. Hashes detect changes; '
             'obtain the archive and expected checksums through a trusted channel.\n')
    (output / 'RELEASE_NOTES.md').write_text(notes, encoding='utf-8')
    names = [archive.name, 'BUNDLE_MANIFEST.json', 'RELEASE_NOTES.md']
    (output / 'SHA256SUMS').write_text(''.join(audit.sha((output / name).read_bytes()) + '  ' + name + '\n'
                                            for name in sorted(names)), encoding='utf-8')
    marker.unlink()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate', required=True, type=Path)
    parser.add_argument('--validation', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    try:
        result = bundle(args.candidate, args.validation, args.output)
    except (OSError, ValueError, TypeError, KeyError, zipfile.BadZipFile):
        print(json.dumps({'status': 'blocked', 'publicationAuthorized': False,
                          'reason': 'Invalid/stale evidence, unsafe/existing output or incomplete distribution'}))
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
