"""Invoke a declared external FSCR Python script with private configured dependencies.

This solution-owned adapter implements no authentication or Fusion operations.
Selected workflow, properties, effect authorization and output paths remain the
caller's responsibility under the FSCR context contract.
"""
import argparse
import json
import os
from pathlib import Path
import runpy
import site
import sys

ROOT = Path(__file__).resolve().parents[2]


def invoke(registry, script_name, arguments):
    runpy.run_path(str(ROOT / "core" / "turn_guard.py"))["verify_entry"]()
    config = json.loads(Path(registry).read_text(encoding='utf-8-sig'))
    selected = config['packages']['fscr']
    if selected.get('readOnly') is not True:
        raise ValueError('External package must be declared read-only')
    package = Path(selected['root']).resolve(strict=True)
    if not package.is_dir() or package.is_relative_to(ROOT) or ROOT.is_relative_to(package):
        raise ValueError('Package and framework roots must be separate')
    relative = Path(script_name)
    if relative.is_absolute() or '..' in relative.parts:
        raise ValueError('Choose a package-relative script')
    script = (package / relative).resolve(strict=True)
    if not script.is_relative_to(package) or script.suffix != '.py' or not script.is_file():
        raise ValueError('Choose an existing Python script inside the selected package')
    dependencies = config.get('runtimes', {}).get('fscrAdditionalPythonDependencies')
    if dependencies:
        dependencies = Path(dependencies).resolve(strict=True)
        if not dependencies.is_dir() or dependencies.is_relative_to(package):
            raise ValueError('Private dependencies must be outside the package')
    # Set before any upstream import, including configured .pth processing.
    sys.dont_write_bytecode = True
    os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
    if dependencies:
        site.addsitedir(str(dependencies))
    os.chdir(package)
    sys.path.insert(0, str(script.parent))
    sys.argv = [str(script), *arguments]
    runpy.run_path(str(script), run_name='__main__')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--registry', type=Path, default=ROOT / 'project/local-setup/package-config.json')
    parser.add_argument('script', help='Declared script relative to the separately installed FSCR root')
    parser.add_argument('arguments', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    try:
        invoke(args.registry, args.script, args.arguments)
        return 0
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(json.dumps({'status': 'blocked', 'errorType': type(exc).__name__,
                          'reason': 'Invalid local registry, separate package, dependency directory or script selection'}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
