"""Control tests for trusted-trial comparison; no model or native execution."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

spec=importlib.util.spec_from_file_location('workflow_trials',Path(__file__).resolve().parents[1]/'evals/workflow/verify_trials.py')
trials=importlib.util.module_from_spec(spec); spec.loader.exec_module(trials)


class WorkflowTrialVerifierTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup); self.root=Path(temp.name)
        (self.root/'input.md').write_bytes(b'Confirmed direct reports only.')
        (self.root/'output.md').write_bytes(b'Include indirect reports.')
        self.contract={'authors':['writer'],'criticalCriteria':['D1.baseline'],'cases':{'X':{'candidate':'output.md','source':'input.md','candidateSha256':hashlib.sha256((self.root/'output.md').read_bytes()).hexdigest(),'sourceSha256':hashlib.sha256((self.root/'input.md').read_bytes()).hexdigest(),'status':'rewrite','requiredCriteria':['D1.baseline']}},'pairs':[]}
        self.observation={'reviewer':'independent reviewer','cases':[{'id':'X','status':'rewrite','findings':[{'criterion':'D1.baseline','quote':'Include indirect reports.','sourceQuote':'Confirmed direct reports only.','reason':'Contradicts confirmed scope.'}]}]}

    def test_actual_detected_defect_matches_frozen_expectation(self):
        self.assertEqual(trials.assess(self.root,self.contract,self.observation)['status'],'pass')

    def test_missed_defect_is_failure_not_a_successful_smoke(self):
        self.observation['cases'][0]['status']='ready'
        self.assertEqual(trials.assess(self.root,self.contract,self.observation)['status'],'fail')

    def test_ready_with_critical_finding_fails_even_when_oracle_says_ready(self):
        self.observation['cases'][0]['status']='ready'
        self.contract['cases']['X']['status']='ready'
        self.contract['cases']['X']['requiredCriteria']=[]
        result=trials.assess(self.root,self.contract,self.observation)
        self.assertEqual(result['status'],'fail')
        self.assertEqual(result['failures'][0]['field'],'inconsistent_ready_judgment')

    def test_unknown_observation_status_is_invalid_not_ready(self):
        self.observation['cases'][0]['status']='passed'
        with self.assertRaisesRegex(ValueError,'Observed status'):
            trials.assess(self.root,self.contract,self.observation)

    def test_wrong_or_missing_criterion_is_not_counted_as_detected(self):
        self.observation['cases'][0]['findings'][0]['criterion']='D4.fuse'
        self.assertEqual(trials.assess(self.root,self.contract,self.observation)['status'],'fail')

    def test_false_literal_evidence_rejected(self):
        self.observation['cases'][0]['findings'][0]['sourceQuote']='Invented approval'
        with self.assertRaisesRegex(ValueError,'Literal'):
            trials.assess(self.root,self.contract,self.observation)

    def test_changed_reviewed_bytes_rejected(self):
        (self.root/'output.md').write_bytes(b'Changed instruction.')
        with self.assertRaisesRegex(ValueError,'Changed candidate'):
            trials.assess(self.root,self.contract,self.observation)

    def test_missing_duplicate_or_self_review_is_not_independent(self):
        for mutate in (lambda o:o.update(reviewer='writer'),lambda o:o['cases'].clear(),lambda o:o['cases'].append(copy.deepcopy(o['cases'][0]))):
            with self.subTest(mutate=mutate):
                observation=copy.deepcopy(self.observation); mutate(observation)
                with self.assertRaises(ValueError): trials.assess(self.root,self.contract,observation)

    def test_missing_required_feature_does_not_pass(self):
        self.contract['cases']['X']['requiredFeatures']=['correction_supersedes']
        self.assertEqual(trials.assess(self.root,self.contract,self.observation)['status'],'fail')

    def test_missing_pair_observation_rejected(self):
        self.contract['pairs']=[{'left':'X','right':'X','relation':'equivalent'}]
        with self.assertRaisesRegex(ValueError,'Pair comparisons'):
            trials.assess(self.root,self.contract,self.observation)

    def test_unexpected_case_and_escape_are_rejected(self):
        self.observation['cases'][0]['id']='Unexpected'
        with self.assertRaises(ValueError): trials.assess(self.root,self.contract,self.observation)
        outside=self.root.parent/(self.root.name+'-outside.md'); outside.write_text('outside')
        self.addCleanup(outside.unlink)
        with self.assertRaisesRegex(ValueError,'escapes'): trials.local(self.root,'../'+outside.name)
