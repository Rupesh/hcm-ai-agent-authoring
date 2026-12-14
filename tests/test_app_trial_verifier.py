"""Regression controls for held-out App comparisons; no model or native invocation."""
import copy
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('app_trials', ROOT / 'evals/experience/verify_app_trials.py')
verifier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verifier)


class AppTrialVerifierTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        source = ROOT / 'tests/fixtures/app-comparison'
        manifest = json.loads((source / 'pretrial-manifest.json').read_text(encoding='utf-8'))
        outputs = json.loads((source / 'output-manifest.json').read_text(encoding='utf-8'))
        for name in set(manifest['files']) | set(outputs['files']) | {'pretrial-manifest.json', 'output-manifest.json'}:
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / name, target)
        self.review = json.loads((source / 'semantic-review.json').read_text(encoding='utf-8-sig'))

    def test_frozen_synthetic_records_match_without_mutation(self):
        before = {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        result = verifier.assess(self.root, self.review)
        self.assertEqual((result['status'], result['criteriaChecks'], result['pairChecks']), ('pass', 26, 2))
        self.assertEqual(before, {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob('*') if p.is_file()})

    def test_missed_deliberate_defect_is_failure(self):
        next(r for r in self.review['focused_review'] if r['id'] == 'T83')['judgment'] = 'acceptable'
        self.assertEqual(verifier.assess(self.root, self.review)['status'], 'fail')

    def test_rejecting_valid_multi_requirement_control_is_failure(self):
        next(r for r in self.review['focused_review'] if r['id'] == 'T62')['judgment'] = 'requires_revision'
        self.assertEqual(verifier.assess(self.root, self.review)['status'], 'fail')

    def test_wrong_pair_relation_is_failure(self):
        self.review['pairs'][0]['judgment'] = 'different' if self.review['pairs'][0]['judgment'] == 'equivalent' else 'equivalent'
        self.assertEqual(verifier.assess(self.root, self.review)['status'], 'fail')

    def test_missing_duplicate_and_self_review_are_rejected(self):
        baseline = copy.deepcopy(self.review)
        for mutate in (lambda r: r['generation'].pop(),
                       lambda r: r['focused_review'].append(copy.deepcopy(r['focused_review'][0])),
                       lambda r: r['reviewer'].update(id='app_trial_t11')):
            self.review = copy.deepcopy(baseline)
            mutate(self.review)
            with self.assertRaises(ValueError):
                verifier.assess(self.root, self.review)

    def test_changed_candidate_and_fabricated_quotes_are_rejected(self):
        self.review['generation'][0]['checks'][0]['evidence'][0]['quote'] = 'An invented reviewer quote that is absent.'
        with self.assertRaisesRegex(ValueError, 'Quote is absent'):
            verifier.assess(self.root, self.review)
        self.review['generation'][0]['checks'][0]['evidence'][0]['quote'] = 'schemaVersion'
        path = self.root / 'outputs/T11.json'
        path.write_text('{}', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'Changed frozen'):
            verifier.assess(self.root, self.review)
