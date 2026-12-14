"""Check central-master updates, drift protection, and package boundaries offline."""

import importlib.util
from pathlib import Path
import tempfile
import unittest


MODULE_PATH = Path(__file__).resolve().parents[1] / "integrations/aistudio/run.py"
SPEC = importlib.util.spec_from_file_location("aistudio_configuration", MODULE_PATH)
launcher = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(launcher)


def settings(host="https://example.invalid"):
    return (f"aistudio.fa-host={host}\n"
            "aistudio.clientId=synthetic-public-client\n"
            "aistudio.orchestratorTokenUrl=https://example.invalid/tokens\n"
            "aistudio.primaryScope=synthetic-scope\n"
            "aistudio.redirectUri=http://127.0.0.1:43188/callback\n"
            "aistudio.tenant=https://identity.example.invalid\n"
            "aistudio.dev-mode=false\n").encode()


class ConfigurationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.master = self.root / "central.properties"
        self.master.write_bytes(settings())
        self.projects = self.root / "project"
        self.workspace = self.projects / "case/studio"
        self.package = self.root / "upstream"

    def prepare(self):
        return launcher.prepare_workspace(self.master, self.workspace, [self.package], self.projects)

    def test_master_update_propagates_without_changing_master(self):
        target = self.prepare()
        updated = settings("https://updated.example.invalid")
        self.master.write_bytes(updated)
        self.prepare()
        self.assertEqual(updated, target.read_bytes())
        self.assertEqual(updated, self.master.read_bytes())

    def test_unmanaged_conflicting_file_is_preserved(self):
        self.workspace.mkdir(parents=True)
        target = self.workspace / "env.properties"
        target.write_bytes(b"local override")
        with self.assertRaises(ValueError):
            self.prepare()
        self.assertEqual(b"local override", target.read_bytes())

    def test_drift_after_managed_copy_is_preserved(self):
        target = self.prepare()
        target.write_bytes(b"changed outside launcher")
        with self.assertRaises(ValueError):
            self.prepare()
        self.assertEqual(b"changed outside launcher", target.read_bytes())

    def test_package_output_and_workspace_escape_are_rejected(self):
        with self.assertRaises(ValueError):
            launcher.prepare_workspace(self.master, self.package / "studio", [self.package], self.root)
        self.assertFalse(self.package.exists())
        with self.assertRaises(ValueError):
            launcher.prepare_workspace(self.master, self.root / "elsewhere", [], self.projects)

    def test_sensitive_and_duplicate_keys_are_rejected_before_copy(self):
        for extra in (b"aistudio.accessToken=synthetic-not-a-real-token\n", b"aistudio.clientId=another\n"):
            self.master.write_bytes(settings() + extra)
            with self.assertRaises(ValueError):
                self.prepare()
        self.assertFalse(self.workspace.exists())


if __name__ == "__main__":
    unittest.main()
