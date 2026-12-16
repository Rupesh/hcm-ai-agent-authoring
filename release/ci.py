"""Run source-only candidate gates; no Oracle packages, services or publication."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from release import audit, bundle as distribution, prepare, validate


def run(output, interpreter):
    output = Path(output).resolve()
    private = ROOT / 'project/local-setup/community-release'
    if not output.is_relative_to(private) or output == private:
        raise ValueError('Use a fresh private community-release run directory')
    output.mkdir(parents=True, exist_ok=False)
    manifest = audit.load((ROOT / 'release/community-files.json').read_bytes())
    # A checkout must test what it ships. Keep preparation overlays out of CI.
    if any(row['source'] != row['target'] for row in manifest.get('files', [])):
        raise ValueError('Distribution source differs from its checkout path')
    result = audit.audit(ROOT, manifest)
    (output / 'audit.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    if not result['technicalReady']:
        raise ValueError('Technical source audit blocked; inspect the private audit report')
    candidate = output / 'candidate'
    prepare.prepare(ROOT, manifest, candidate)
    result = validate.validate(candidate, [Path(interpreter).resolve(strict=True)], output / 'validation')
    if result['status'] == 'pass':
        result['distribution'] = distribution.bundle(candidate, output / 'validation/validation.json', output / 'distribution')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        result = run(args.output, sys.executable)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print('Offline CI blocked: ' + str(exc), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0 if result['status'] == 'pass' else 2


if __name__ == '__main__':
    raise SystemExit(main())
