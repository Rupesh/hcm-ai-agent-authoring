"""Portable FSCR launcher tests using a temporary fake package only."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

LAUNCHER = Path(__file__).resolve().parents[1] / 'integrations/fscr/run.py'


class FscrLauncherTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.package = self.root / 'external'
        self.package.mkdir()
        (self.package / 'helper.py').write_text('VALUE = 7\n', encoding='utf-8')
        (self.package / 'probe.py').write_text(
            "import helper, json, os, sys\nprint(json.dumps({'value':helper.VALUE,'args':sys.argv[1:],'cwd':os.getcwd(),'noCache':sys.dont_write_bytecode}))\n",
            encoding='utf-8')
        self.config = {'packages': {'fscr': {'root': str(self.package), 'readOnly': True}}, 'runtimes': {}}
        self.registry = self.root / 'registry.json'

    def run_launcher(self, *args):
        self.registry.write_text(json.dumps(self.config), encoding='utf-8')
        return subprocess.run([sys.executable, str(LAUNCHER), '--registry', str(self.registry), *args],
                              capture_output=True, text=True, timeout=20)

    def test_fake_invocation_preserves_package_and_arguments(self):
        before = {p.name: p.read_bytes() for p in self.package.iterdir()}
        r = self.run_launcher('probe.py', '--properties', 'synthetic.properties', '--method', 'GET')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        actual = json.loads(r.stdout)
        self.assertEqual(actual['args'], ['--properties', 'synthetic.properties', '--method', 'GET'])
        self.assertTrue(actual['noCache'])
        self.assertEqual(Path(actual['cwd']).resolve(), self.package.resolve())
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.package.iterdir()})

    def test_help_needs_no_registry_or_package(self):
        r = subprocess.run([sys.executable, str(LAUNCHER), '--help'], capture_output=True, timeout=20)
        self.assertEqual(r.returncode, 0)

    def test_escape_missing_script_and_non_python_rejected(self):
        for name in ('../outside.py', 'absent.py', 'helper.txt'):
            with self.subTest(name=name):
                self.assertEqual(self.run_launcher(name).returncode, 2)

    def test_writable_declaration_and_nested_dependencies_rejected(self):
        self.config['packages']['fscr']['readOnly'] = False
        self.assertEqual(self.run_launcher('probe.py').returncode, 2)
        self.config['packages']['fscr']['readOnly'] = True
        self.config['runtimes']['fscrAdditionalPythonDependencies'] = str(self.package)
        self.assertEqual(self.run_launcher('probe.py').returncode, 2)

    def test_optional_external_dependency_directory(self):
        dependencies = self.root / 'private-deps'
        dependencies.mkdir()
        (dependencies / 'addon.py').write_text('VALUE = 9\n', encoding='utf-8')
        (self.package / 'probe.py').write_text('import addon\nprint(addon.VALUE)\n', encoding='utf-8')
        self.config['runtimes']['fscrAdditionalPythonDependencies'] = str(dependencies)
        r = self.run_launcher('probe.py')
        self.assertEqual((r.returncode, r.stdout.strip()), (0, '9'))
        self.assertFalse((dependencies / '__pycache__').exists())

    def test_upstream_exit_status_is_retained(self):
        (self.package / 'probe.py').write_text('raise SystemExit(7)\n', encoding='utf-8')
        self.assertEqual(self.run_launcher('probe.py').returncode, 7)
