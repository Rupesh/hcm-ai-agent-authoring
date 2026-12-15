"""Offline gate failure propagation and narrowly selected workflow support."""
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from release import audit, ci


class ReleaseCITests(unittest.TestCase):
    def test_only_named_ci_workflow_is_admitted(self):
        for name in ('.github/workflows/offline.yml', 'release/public/.github/workflows/offline.yml'):
            self.assertEqual(audit.allowed(name).as_posix(), name)
        for name in ('.github/workflows/send.yml', '.github/workflows/private.json',
                     'release/public/.github/workflows/send.yml'):
            with self.subTest(name=name), self.assertRaises(ValueError):
                audit.allowed(name)

    def test_audit_failure_stops_before_preparation(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'release').mkdir()
            (root / 'release/community-files.json').write_text('{}')
            with patch.object(ci, 'ROOT', root), patch.object(ci.audit, 'audit', return_value={'technicalReady': False}), \
                    patch.object(ci.prepare, 'prepare') as prepare:
                with self.assertRaises(ValueError):
                    ci.run(root / 'project/local-setup/community-release/test', __file__)
                prepare.assert_not_called()

    def test_validation_block_and_exception_are_not_success(self):
        for result in ({'status': 'blocked'}, ValueError('Synthetic integrity failure')):
            with self.subTest(result=type(result).__name__), patch('sys.argv', ['ci', '--output', 'unused']), \
                    patch.object(ci, 'run', side_effect=result if isinstance(result, Exception) else None,
                                 return_value=result):
                self.assertEqual(ci.main(), 2)

    def test_output_outside_private_tree_is_rejected(self):
        with self.assertRaises(ValueError):
            ci.run(ci.ROOT / 'release/forbidden-output', __file__)


if __name__ == '__main__':
    unittest.main()
