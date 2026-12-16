"""Isolated deployment checks. No upstream CLI or service calls."""
from pathlib import Path
import importlib.util
import json
import shutil
import tempfile
import unittest
from unittest.mock import patch, Mock

from core import business_rules
from release import audit

ROOT = Path(__file__).resolve().parents[1]
REL = Path('integrations/spec-kit')
spec = importlib.util.spec_from_file_location('registration', ROOT / REL / 'bootstrap.py')
registration = importlib.util.module_from_spec(spec)
spec.loader.exec_module(registration)


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        shutil.copytree(ROOT / REL, self.root / REL)

    def test_fresh_offline_and_idempotent(self):
        guide = (ROOT / 'AGENTS.md').read_text(encoding='utf-8')
        for choice in ('Review my requirements', 'Continue without it', 'Explain the benefits'):
            self.assertIn(choice, guide)
        with patch('subprocess.Popen', side_effect=AssertionError('unexpected CLI')), \
                patch('socket.socket.connect', side_effect=AssertionError('network')):
            self.assertEqual(registration.verify(ROOT), 'ready')
            self.assertEqual(registration.verify(self.root), 'missing')
            self.assertEqual(registration.verify(self.root, True), 'ready')
            with patch.object(registration.os, 'link', side_effect=AssertionError('duplicate install')):
                self.assertEqual(registration.verify(self.root, True), 'ready')
        for path in audit.REGISTRATION_PATHS:
            self.assertEqual((ROOT / path).read_bytes(), (self.root / path).read_bytes())
            if path.endswith('.yaml'):
                self.assertIn('allow_implicit_invocation: false', (self.root / path).read_text())

    def test_concurrent_installation(self):
        (self.root / '.hcm-spec-kit-install.lock').mkdir()
        with self.assertRaises(FileExistsError):
            registration.verify(self.root, True)
        self.assertEqual(registration.verify(self.root), 'missing')

    def test_denied_write_rolls_back(self):
        link = registration.os.link
        def deny_prompt(src, dst):
            if dst.name == 'SKILL.md':
                raise PermissionError('restricted')
            link(src, dst)
        with patch.object(registration.os, 'link', deny_prompt), self.assertRaises(PermissionError):
            registration.verify(self.root, True)
        self.assertFalse(any((self.root / name).exists() for name in audit.REGISTRATION_PATHS))
        self.assertEqual(registration.verify(self.root, True), 'ready')

    def test_conflict_preserved(self):
        registration.verify(self.root, True)
        skill = self.root / '.agents/skills/speckit-hcm-authoring-review/SKILL.md'
        skill.write_bytes(b'custom')
        with self.assertRaises(ValueError):
            registration.verify(self.root, True)
        self.assertEqual(skill.read_bytes(), b'custom')

    def test_incompatible_or_changed_release(self):
        source = self.root / REL
        pins = source / 'compatibility.json'
        old = pins.read_bytes()
        pins.write_bytes(old.replace(b'1.4.5', b'9.9.9'))
        with self.assertRaises(ValueError):
            registration.verify(self.root, True)
        pins.write_bytes(old)
        (source / 'commands/review.md').write_bytes(b'changed')
        with self.assertRaises(ValueError):
            registration.verify(self.root, True)
        self.assertFalse((self.root / '.agents').exists())

    def test_private_paths_stay_excluded(self):
        for name in ('.agents/skills/other/SKILL.md', '.agents/secret.json',
                     '.agents/skills/speckit-hcm-authoring-review/hooks.yaml'):
            with self.assertRaises(ValueError):
                audit.allowed(name)

    def test_replay_is_blocked(self):
        texts = {'specKitReview': json.dumps({'case': {'customerContext': 'synthetic'}})}
        business_rules.reserve_review(self.root, '1.0', texts, Mock(spec=['assert_current']))
        with self.assertRaisesRegex(ValueError, 'already reserved'):
            business_rules.reserve_review(self.root, '1.0', texts, Mock(spec=['assert_current']))
