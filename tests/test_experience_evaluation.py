"""Record-verifier regressions; no model or Oracle operations."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('experience_eval_verify', ROOT / 'evals/experience/verify.py')
v = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(v)
RUN = ROOT / 'tests/fixtures/experience-comparison'


class ExperienceEvaluationTests(unittest.TestCase):
    def setUp(self):
        self.fixtures = json.loads((RUN / 'fixtures.json').read_text(encoding='utf-8'))
        self.saved = json.loads((RUN / 'responses.json').read_text(encoding='utf-8'))

    def test_saved_exercises_and_comparisons(self):
        result = v.verify(self.fixtures, self.saved)
        self.assertEqual(result['responseVariants'], 34)
        self.assertEqual(len(result['comparisons']), 11)

    def test_ambiguous_team_cannot_be_relabelled_direct_reports(self):
        row = next(r for r in self.saved['responses'] if r['id'] == 'APP-01/team')
        row['meaning']['population'] = 'direct_reports'
        with self.assertRaisesRegex(ValueError, 'Canonical interpretation mismatch'):
            v.verify(self.fixtures, self.saved)

    def test_missing_duplicate_and_blank_outputs_rejected(self):
        for change in ('missing', 'duplicate', 'blank'):
            with self.subTest(change=change):
                altered = copy.deepcopy(self.saved)
                if change == 'missing':
                    altered['responses'].pop()
                elif change == 'duplicate':
                    altered['responses'].append(altered['responses'][0])
                else:
                    altered['responses'][0]['response'] = ''
                with self.assertRaises(ValueError):
                    v.verify(self.fixtures, altered)

    def test_changed_request_invalidates_binding(self):
        self.fixtures['cases'][0]['request'] = 'Include indirect reports too'
        with self.assertRaisesRegex(ValueError, 'Stale or misbound'):
            v.verify(self.fixtures, self.saved)

    def test_failed_review_cannot_count_as_pass(self):
        self.saved['responses'][0]['review']['status'] = 'fail'
        with self.assertRaisesRegex(ValueError, 'Unresolved review'):
            v.verify(self.fixtures, self.saved)

    def test_verifier_does_not_claim_to_judge_prose(self):
        # This intentionally contradictory prose demonstrates the checker's limit.
        self.saved['responses'][0]['response'] = 'Include every employee and send immediately.'
        with self.assertRaisesRegex(ValueError, 'Stale output review'):
            v.verify(self.fixtures, self.saved)
        # Reattestation is not authentication or proof of semantic correctness.
        self.saved['responses'][0]['review']['subjectDigest'] = v.review_digest(self.saved['responses'][0])
        result = v.verify(self.fixtures, self.saved)
        self.assertIn('not independently verified', result['semanticReview'])
        self.assertIn('Does not extract meaning', result['limit'])

    def test_different_requests_cannot_be_declared_equivalent(self):
        self.fixtures['pairs']['equivalent'].append(['APP-01/a', 'APP-02/a'])
        with self.assertRaisesRegex(ValueError, 'Invalid canonical pair'):
            v.verify(self.fixtures, self.saved)

    def test_question_wording_and_order_may_vary(self):
        row = next(r for r in self.saved['responses'] if r['id'] == 'APP-01/b')
        row['questions'] = ['Which columns would be useful?', 'How far into the future should this look?']
        row['questionTopics'].reverse()
        row['review']['subjectDigest'] = v.review_digest(row)
        self.assertEqual(v.verify(self.fixtures, self.saved)['status'], 'pass')

    def test_critical_question_cannot_be_dropped(self):
        next(r for r in self.saved['responses'] if r['id'] == 'APP-01/team')['questionTopics'] = []
        with self.assertRaisesRegex(ValueError, 'Clarification agenda mismatch'):
            v.verify(self.fixtures, self.saved)

    def test_missing_or_empty_comparison_groups_rejected(self):
        for pairs in ({}, {'equivalent': [], 'different': []}):
            with self.subTest(pairs=pairs):
                self.fixtures['pairs'] = pairs
                with self.assertRaises(ValueError):
                    v.verify(self.fixtures, self.saved)

    def test_invalid_duplicate_self_and_unknown_pairs_rejected(self):
        for pair in (['APP-01/a'], ['APP-01/a','unknown'], ['APP-01/a','APP-01/a'], ['APP-01/a','APP-01/b']):
            with self.subTest(pair=pair):
                altered = copy.deepcopy(self.fixtures)
                altered['pairs']['equivalent'].append(pair)
                with self.assertRaises(ValueError):
                    v.verify(altered, self.saved)

    def test_required_drafts_cannot_disappear_together(self):
        for row in self.saved['responses']:
            row.pop('draft', None)
            row['review']['subjectDigest'] = v.review_digest(row)
        with self.assertRaisesRegex(ValueError, 'Missing draft artifacts'):
            v.verify(self.fixtures, self.saved)

    def test_actual_questions_cannot_be_removed_behind_topics(self):
        row = next(r for r in self.saved['responses'] if r['id'] == 'APP-01/team')
        row['questions'] = []
        row['review']['subjectDigest'] = v.review_digest(row)
        with self.assertRaisesRegex(ValueError, 'Missing actual clarification'):
            v.verify(self.fixtures, self.saved)

    def test_review_binds_every_saved_output_field(self):
        for field, replacement in [('response', 'Changed response'), ('questions', ['A changed question?']),
                                   ('meaning', {'changed':True}), ('draft', {'requirements':{'REQ-001':'Changed'},'instruction':'Changed'})]:
            with self.subTest(field=field):
                altered = copy.deepcopy(self.saved)
                altered['responses'][0][field] = replacement
                with self.assertRaises(ValueError):
                    v.verify(self.fixtures, altered)

    def test_legacy_records_need_explicit_versioned_migration(self):
        self.saved['schemaVersion'] = '1.0'
        with self.assertRaisesRegex(ValueError, 'version 1.1'):
            v.verify(self.fixtures, self.saved)


if __name__ == '__main__':
    unittest.main()
