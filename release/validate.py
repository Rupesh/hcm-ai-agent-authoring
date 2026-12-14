"""Validate a pinned local candidate with isolated Python paths; no publication."""
import argparse
import sys
if __name__ == '__main__':
    sys.dont_write_bytecode = True
import importlib.util
import json
import os
import re
from pathlib import Path
import subprocess

SPEC = importlib.util.spec_from_file_location('_candidate_audit', Path(__file__).with_name('audit.py'))
audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit)
ROOT = Path(__file__).resolve().parents[1]
CONTROLS = {'release/community-files.json', 'CANDIDATE_MANIFEST.json'}
RECEIPT_FIELDS = {'schemaVersion', 'status', 'publicationAuthorized', 'sourceManifestCanonicalSha256',
                  'candidateManifestSha256', 'files', 'validation'}


def controls_digest(candidate):
    return audit.sha(json.dumps({name: audit.sha(audit.contained_file(candidate, name).read_bytes())
                                for name in sorted(CONTROLS)}, sort_keys=True).encode())


def verify(candidate, *, expected_controls_digest=None):
    candidate = Path(candidate).resolve(strict=True)
    if (candidate / 'CANDIDATE_INCOMPLETE.json').exists():
        raise ValueError('Incomplete candidate cannot be validated')
    raw_manifest = audit.contained_file(candidate, 'release/community-files.json').read_bytes()
    manifest = audit.load(raw_manifest)
    receipt = audit.load(audit.contained_file(candidate, 'CANDIDATE_MANIFEST.json').read_bytes())
    if (not isinstance(receipt, dict) or set(receipt) != RECEIPT_FIELDS or receipt['schemaVersion'] != '1.0'
            or receipt['status'] != 'prepared_not_validated' or receipt['publicationAuthorized'] is not False
            or receipt['validation'] != 'pending; source development results do not validate this candidate'
            or manifest.get('publicationApproval') != 'not_granted'):
        raise ValueError('Invalid or approval-claiming draft preparation receipt')
    for key in ('sourceManifestCanonicalSha256', 'candidateManifestSha256'):
        if not isinstance(receipt[key], str) or not re.fullmatch(r'[0-9a-f]{64}', receipt[key]):
            raise ValueError('Invalid receipt provenance/control fingerprint')
    expected = {r['target']: r['sha256'] for r in manifest['files']}
    if receipt['files'] != expected or receipt['candidateManifestSha256'] != audit.sha(raw_manifest):
        raise ValueError('Candidate control/receipt changed')
    if any(r['source'] != r['target'] for r in manifest['files']):
        raise ValueError('Candidate must be self-contained, without development overlays')
    actual = {p.relative_to(candidate).as_posix() for p in candidate.rglob('*') if p.is_file()}
    if actual != set(expected) | CONTROLS:
        raise ValueError('Unselected files or missing sources in candidate')
    checked = audit.audit(candidate, manifest)
    if not checked['technicalReady']:
        raise ValueError('Candidate source, content or link check failed')
    if expected_controls_digest is not None and controls_digest(candidate) != expected_controls_digest:
        raise ValueError('Candidate control bytes changed from the reviewed snapshot')
    return manifest, audit.sha(json.dumps(expected, sort_keys=True).encode())


RUNNER = """import importlib.metadata, json, pathlib, site, sys, unittest
root = pathlib.Path.cwd().resolve()
prefix = pathlib.Path(sys.prefix).resolve()
assert sys.prefix != sys.base_prefix, 'Use a fresh virtual environment with declared development dependencies'
assert site.ENABLE_USER_SITE is False, 'User site must be disabled'
assert 'include-system-site-packages = false' in (prefix/'pyvenv.cfg').read_text(encoding='utf-8').lower(), 'System site packages must be disabled'
dependencies = {}
for line in (root/'requirements-dev.txt').read_text(encoding='utf-8').splitlines():
    line = line.strip()
    if not line or line.startswith('#'): continue
    requirement, separator, marker = line.partition(';')
    if separator:
        assert marker.strip() == 'python_version < "3.14"', 'Unreviewed dependency marker'
        if sys.version_info >= (3, 14): continue
    name, expected = requirement.strip().split('==')
    distribution = importlib.metadata.distribution(name)
    assert distribution.version == expected, 'Development dependency version mismatch: ' + name
    assert pathlib.Path(distribution.locate_file('')).resolve().is_relative_to(prefix), 'Dependency is outside the private virtual environment'
    dependencies[name] = distribution.version
sys.path.insert(0, str(root))
import core
assert all(pathlib.Path(p).resolve().is_relative_to(root) for p in core.__path__)
suite = unittest.defaultTestLoader.discover('tests')
result = unittest.TextTestRunner(verbosity=1).run(suite)
print('CANDIDATE_TEST_RESULT=' + json.dumps({'testsRun':result.testsRun, 'failures':len(result.failures), 'errors':len(result.errors), 'skipped':len(result.skipped), 'developmentDependencies':dependencies}))
raise SystemExit(0 if result.wasSuccessful() and not result.skipped else 1)
"""


def validate(candidate, interpreters, output):
    controls = controls_digest(candidate)
    manifest, digest = verify(candidate, expected_controls_digest=controls)
    output = Path(output).resolve()
    permitted = ROOT / 'project/local-setup/community-release'
    if not output.is_relative_to(permitted) or output == permitted or output.is_relative_to(candidate):
        raise ValueError('Use a fresh private report directory outside the candidate')
    output.mkdir(parents=True, exist_ok=False)
    results = []
    environment = {**os.environ, 'PYTHONPATH': '', 'PYTHONNOUSERSITE': '1', 'PYTHONDONTWRITEBYTECODE': '1'}
    for i, executable in enumerate(interpreters):
        version = subprocess.run([str(executable), '-I', '-S', '--version'], capture_output=True, text=True, timeout=30, env=environment)
        process = subprocess.run([str(executable), '-I', '-B', '-c', RUNNER], cwd=candidate, env=environment,
                                 capture_output=True, text=True, timeout=600)
        (output / f'python-{i}-stdout.txt').write_text(process.stdout, encoding='utf-8')
        (output / f'python-{i}-stderr.txt').write_text(process.stderr, encoding='utf-8')
        lines = [line for line in process.stdout.splitlines() if line.startswith('CANDIDATE_TEST_RESULT=')]
        counts = json.loads(lines[-1].split('=', 1)[1]) if len(lines) == 1 else {}
        expected = manifest.get('expectedOfflineTests')
        ok = (version.returncode == process.returncode == 0 and type(expected) is int and expected > 0
              and counts.get('testsRun') == expected and all(counts.get(k) == 0 for k in ('failures', 'errors', 'skipped')))
        row = {'version': version.stdout.strip(), 'exitCode': process.returncode, 'counts': counts, 'status': 'pass' if ok else 'blocked'}
        results.append(row)
        (output / 'progress.json').write_text(json.dumps(results, indent=2) + '\n', encoding='utf-8')
        if not ok:
            break
    _, after = verify(candidate, expected_controls_digest=controls)
    result = {'status': 'pass' if results and len(results) == len(interpreters) and all(r['status'] == 'pass' for r in results) and after == digest else 'blocked',
              'filesDigest': digest, 'runtimes': results, 'publicationAuthorized': False,
              'controlsDigest': controls,
              'candidateIdentityDigest': audit.sha(json.dumps({'files': digest, 'controls': controls}, sort_keys=True).encode()),
              'hostPlatform': sys.platform,
              'scope': 'fresh source tree on the reported platform, isolated Python paths, no registry/Oracle packages/seeds/private projects; fake package mechanics and declared test dependencies in private virtual environments only',
              'limit': 'Not a second physical host, OS sandbox, native OAuth/RBAC/build/ATLAS validation or maintainer/publication approval.'}
    (output / 'validation.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate', type=Path, required=True)
    parser.add_argument('--python', action='append', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        candidate = args.candidate.resolve(strict=True)
        if not candidate.is_relative_to(ROOT / 'project/local-setup/community-release'):
            raise ValueError('Select a prepared private community candidate')
        result = validate(candidate, args.python or [Path(sys.executable)], args.output)
        print(json.dumps(result, indent=2))
        return 0 if result['status'] == 'pass' else 2
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError):
        print(json.dumps({'status': 'blocked', 'reason': 'Candidate inventory, interpreter, tests or output check failed; preserve partial logs', 'publicationAuthorized': False}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
