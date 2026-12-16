"""Offline only. No registered skill or network dependency."""
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import business_rules_stub as fixture
import test_readiness

rules = fixture.rules
ROOT = Path(__file__).resolve().parents[1]


class ReviewTests(unittest.TestCase):
    def setUp(self):
        base = test_readiness.ReadinessTests()
        base.setUp()
        self.addCleanup(base.doCleanups)
        self.root, self.state, self.manifest = base.root, base.state, base.manifest
        template = ROOT / 'project/_template'
        path = json.loads((template / 'state.json').read_bytes())['artifacts']['spec-kit-review']
        self.state['artifacts']['spec-kit-review'] = path
        self.path = self.root / path
        self.record = json.loads((template / path).read_bytes())
        self.case = {k: self.state[k] for k in ('customerContext', 'useCase')}
        self.version = self.state['versions']['requirements']
        self.record.update(case=self.case, requirementsVersion=self.version, offer='Review leave?',
                           response='Please review.', choice='accepted')
        self.dialogue = '\n'.join(['Review leave?', 'Please review.', 'No thanks.', 'Explain.', 'Unavailable.',
                                   'Continue without it.', 'Review complete.', 'Missing dates.', 'Use those dates.'])

    def check(self, before=False):
        rules.validate_spec_kit(dict(case=self.case, versions=dict(requirements=self.version)),
                                dict(decisions=self.dialogue, requirements='Synthetic requirement',
                                     specKitReview=json.dumps(self.record)), before_review=before)

    def test_consent_does_not_execute_or_complete(self):
        with patch('subprocess.Popen', side_effect=AssertionError('unexpected execution')):
            self.check(True)
        with self.assertRaises(ValueError):
            self.check()

    def test_silence_explanation_and_stale_consent(self):
        for change in [dict(choice='explain', response='Explain.'), dict(choice='pending'),
                       dict(response=None), dict(case={}), dict(requirementsVersion='other'),
                       dict(response='not in the dialogue')]:
            with self.subTest(change=change), patch.dict(self.record, change):
                for before in (True, False):
                    with self.assertRaises(ValueError):
                        self.check(before)

    def test_unavailable_requires_fallback_choice(self):
        self.record.update(outcome='unavailable', reviewEvidence='Unavailable.')
        with self.assertRaises(ValueError):
            self.check()
        self.record.update(continueResponse='Continue without it.')
        self.check()
        with self.assertRaises(ValueError):
            self.check(True)

    def test_owner_disposes_findings(self):
        self.record.update(outcome='completed', reviewEvidence='Review complete.')
        self.check()
        finding = dict(finding='Missing dates.', decision='pending', response=None, appliedText=None)
        self.record['findings'].append(finding)
        with self.assertRaises(ValueError):
            self.check()
        finding.update(decision='rejected', response='No thanks.')
        self.check()
        finding.update(decision='accepted', response='Use those dates.')
        with self.assertRaises(ValueError):
            self.check()
        finding.update(appliedText='Synthetic requirement')
        self.check()
        with self.assertRaises(ValueError):
            self.check(True)

    def test_decline_pinned_at_confirmation(self):
        self.record.update(choice='declined', response='No thanks.', outcome='skipped')
        with self.assertRaises(ValueError):
            self.check(True)
        (self.root / 'state.json').write_text(json.dumps(self.state), encoding='utf8')
        with (self.root / 'decisions.md').open('a', encoding='utf8') as out:
            out.write('\n' + self.dialogue)
        self.path.write_text(json.dumps(self.record), encoding='utf8')
        fixture.attach(self.root, self.manifest)
        self.assertTrue(rules.assess(self.root, self.state, self.manifest)['confirmed'])
        self.path.write_text('{}', encoding='utf8')
        with self.assertRaisesRegex(ValueError, 'Stale'):
            rules.assess(self.root, self.state, self.manifest)

    def test_extension_is_prompt_only(self):
        folder = ROOT / 'integrations/spec-kit'
        manifest = (folder / 'extension.yml').read_text(encoding='utf8')
        self.assertNotIn('hooks:', manifest)
        for name in ('intake', 'review'):
            self.assertEqual(manifest.count('name: speckit.hcm-authoring.' + name), 1)
            self.assertTrue((folder / 'commands' / (name + '.md')).is_file())
