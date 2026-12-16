"""Offline HCM registration. Never executes Spec Kit or reads a case."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COMMANDS = ('intake', 'review')
POLICY = b'policy:\n  allow_implicit_invocation: false\n'


def checked(path):
    try:
        mode = path.lstat()
    except FileNotFoundError:
        return False
    if stat.S_ISLNK(mode.st_mode) or getattr(mode, 'st_file_attributes', 0) & 0x400:
        raise ValueError('Linked registration paths are not supported')
    return True


def digest(data):
    return hashlib.sha256(data).hexdigest()


def registration(source):
    pins = json.loads((source / 'compatibility.json').read_bytes())
    if pins['extension'] != '0.3.0' or pins['specify'] != '1.4.5':
        raise ValueError('Unsupported registration version')
    result = {}
    for rel in ['extension.yml'] + ['commands/' + name + '.md' for name in COMMANDS]:
        data = (source / rel).read_bytes()
        if digest(data) != pins['sha256'][rel]:
            raise ValueError('Registration source differs from release')
        if rel == 'extension.yml':
            continue
        name = 'speckit-hcm-authoring-' + Path(rel).stem
        body = data.decode('utf-8').replace('\r\n', '\n')
        if not body.startswith('---\n') or '\n---\n' not in body[4:]:
            raise ValueError('Invalid command header')
        skill = ('---\nname: ' + name + '\n' + body[4:]).encode()
        result[name] = {'agents/openai.yaml': POLICY, 'SKILL.md': skill}
    return result


def verify(root=ROOT, repair=False):
    expected = registration(root / 'integrations/spec-kit')
    base = root / '.agents/skills'
    paths = [base.parent, base]
    for name in expected:
        paths.extend([base / name, base / name / 'agents'])
    for path in paths:
        if checked(path) and not path.is_dir():
            raise ValueError('Unexpected workspace layout')
    missing = []
    for name, files in expected.items():
        for rel, data in files.items():
            target = base / name / rel
            if not checked(target):
                missing.append((target, data))
            elif not target.is_file() or target.read_bytes() != data:
                raise ValueError('Conflicting registration. Preserve it for administrator review.')
    if not missing:
        return 'ready'
    if not repair:
        return 'missing'
    # One writer, no destructive updates. Publish policies before their prompts.
    lock = root / '.hcm-spec-kit-install.lock'
    lock.mkdir()
    written = []
    try:
        for target, data in missing:
            target.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
                staged = Path(tmp) / 'registration'
                staged.write_bytes(data)
                os.link(staged, target)
                written.append((target, data))
        if verify(root) != 'ready':
            raise ValueError('Incomplete installation')
        return 'ready'
    except Exception:
        for target, data in reversed(written):
            if checked(target) and target.read_bytes() == data:
                target.unlink()
        raise
    finally:
        lock.rmdir()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repair-missing', action='store_true')
    args = parser.parse_args()
    try:
        status = verify(repair=args.repair_missing)
    except (OSError, ValueError, KeyError, TypeError) as error:
        status = 'unavailable'
        print('Administrator diagnostic: ' + type(error).__name__)
    print(json.dumps({'registration': status, 'invoked': False}))
    return 0 if status == 'ready' else 2


if __name__ == '__main__':
    raise SystemExit(main())
