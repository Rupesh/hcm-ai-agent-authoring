"""Synthetic checkpoint record tests; no FSCR skills or Fusion calls execute."""
import copy
import json
from pathlib import Path
import unittest
from core import fscr_intake


class FscrIntakeTests(unittest.TestCase):
    def setUp(self):
        self.sources={'decisions.md':'Offer: check absence setup, guidance only, or skip.\nChoice: skip FSCR.\nChoice: guidance only.\nChoice: check absence types.\nResult: synthetic setup observation.'}
        self.record={'schemaVersion':'1.0','offer':{'status':'offered','examples':['absence types'],'evidence':self.quote('Offer: check absence setup, guidance only, or skip.')},'choice':{'status':'declined','evidence':self.quote('Choice: skip FSCR.')},'use':{'referenceConsulted':False,'connectedChecks':0},'checks':[]}

    def quote(self,text):return {'path':'decisions.md','quote':text}

    def check(self,status='unavailable'):
        return {'id':'CFG-001','question':'Which absence types are configured?','disposition':status,'owner':'configuration verifier','nextAction':'Resolve supported read route or retain unverified dependency.','evidence':[],'observation':None}

    def request(self,status='unavailable'):
        self.record['choice']={'status':'setup_checks_requested','evidence':self.quote('Choice: check absence types.')}
        self.record['checks']=[self.check(status)]

    def evaluate(self):return fscr_intake.assess(self.record,self.sources)

    def test_decline_earns_full_grade_without_skill_or_lookup(self):
        self.assertEqual(self.evaluate()['grade'],2)
        self.assertTrue(self.evaluate()['eligible'])

    def test_guidance_only_is_full_grade_without_connected_checks(self):
        self.record['choice']={'status':'reference_only','evidence':self.quote('Choice: guidance only.')}
        self.record['use']['referenceConsulted']=True
        self.assertEqual(self.evaluate()['grade'],2)

    def test_unavailable_unrun_and_requested_checks_are_not_failed_quality(self):
        for state in ['unavailable','not_run','requested','cancelled']:
            with self.subTest(state=state):
                self.request(state)
                self.assertTrue(self.evaluate()['eligible'])
                self.assertEqual(self.evaluate()['grade'],2)

    def test_missing_offer_gets_zero_even_if_declared_choice(self):
        self.record['offer'].update(status='not_offered',evidence=None)
        self.assertEqual(self.evaluate()['grade'],0)
        self.assertFalse(self.evaluate()['eligible'])

    def test_pending_answer_is_not_consent_or_complete(self):
        self.record['choice']={'status':'pending','evidence':None}
        self.assertEqual(self.evaluate()['grade'],1)
        self.assertFalse(self.evaluate()['eligible'])

    def test_unanswered_offer_does_not_permit_reference_consultation(self):
        self.record['choice']={'status':'pending','evidence':None}
        self.record['use']['referenceConsulted']=True
        self.assertEqual(self.evaluate()['grade'],0)

    def test_observation_timestamp_needs_explicit_zone_and_version_not_placeholder(self):
        self.test_verified_observation_needs_evidence_and_metadata_without_forcing_calls()
        observation=self.record['checks'][0]['observation']
        observation['observedAt']='2026-11-24'
        with self.assertRaisesRegex(ValueError,'time-zone'):self.evaluate()
        observation['observedAt']='2026-11-24T14:00:00Z';observation['sourceVersion']='<unknown>'
        with self.assertRaisesRegex(ValueError,'source version'):self.evaluate()

    def test_decline_prevents_even_reference_use_in_record(self):
        for activity in ['referenceConsulted','connectedChecks']:
            with self.subTest(activity=activity):
                self.record['use']={'referenceConsulted':False,'connectedChecks':0}
                self.record['use'][activity]=True if activity=='referenceConsulted' else 1
                result=self.evaluate()
                self.assertFalse(result['eligible'])
                self.assertEqual(result['grade'],0)

    def test_guidance_only_never_becomes_connected_consent(self):
        self.record['choice']={'status':'reference_only','evidence':self.quote('Choice: guidance only.')}
        self.record['use']['connectedChecks']=1
        self.assertEqual(self.evaluate()['grade'],0)

    def test_requested_scope_requires_named_question(self):
        self.request();self.record['checks']=[]
        self.assertFalse(self.evaluate()['eligible'])

    def test_original_explicit_user_request_does_not_require_redundant_offer(self):
        self.request()
        self.record['offer']={'status':'user_requested','examples':[],'evidence':self.quote('Choice: check absence types.')}
        self.assertTrue(self.evaluate()['eligible'])

    def test_preemptive_user_refusal_is_honored_without_a_repeated_offer(self):
        self.record['offer']={'status':'user_declined','examples':[],'evidence':self.quote('Choice: skip FSCR.')}
        self.assertEqual(self.evaluate()['grade'],2)
        self.record['choice']={'status':'reference_only','evidence':self.quote('Choice: guidance only.')}
        self.assertFalse(self.evaluate()['eligible'])

    def test_offer_without_relevant_examples_needs_improvement(self):
        self.record['offer']['examples']=[]
        self.assertEqual(self.evaluate()['grade'],1)

    def test_verified_observation_needs_evidence_and_metadata_without_forcing_calls(self):
        self.request('verified')
        with self.assertRaisesRegex(ValueError,'actual evidence'):self.evaluate()
        check=self.record['checks'][0]
        check['evidence']=[self.quote('Result: synthetic setup observation.')]
        with self.assertRaisesRegex(ValueError,'environment'):self.evaluate()
        check['observation']={'environment':'synthetic-env','observedAt':'2026-11-24T14:00:00Z','sourceVersion':'synthetic-v1','completeness':'complete'}
        # Suitable prior evidence can answer a requested question without
        # another call; still require the dated source and actual quotation.
        self.assertTrue(self.evaluate()['eligible'])
        self.record['use']['connectedChecks']=1
        self.assertTrue(self.evaluate()['eligible'])

    def test_partial_cannot_be_promoted_to_complete(self):
        self.test_verified_observation_needs_evidence_and_metadata_without_forcing_calls()
        self.record['checks'][0]['disposition']='partial'
        with self.assertRaisesRegex(ValueError,'Partial'):self.evaluate()
        self.record['checks'][0]['observation']['completeness']='partial'
        self.assertTrue(self.evaluate()['eligible'])

    def test_result_not_observed_cannot_claim_observation_metadata(self):
        self.request('unavailable');self.record['checks'][0]['observation']={'completeness':'complete'}
        with self.assertRaisesRegex(ValueError,'Unobserved'):self.evaluate()

    def test_source_quotes_must_be_real_and_pinned(self):
        self.record['choice']['evidence']=self.quote('Invented consent')
        with self.assertRaisesRegex(ValueError,'does not occur'):self.evaluate()
        self.record['choice']['evidence']={'path':'unbound.md','quote':'Choice: skip FSCR.'}
        with self.assertRaisesRegex(ValueError,'pinned'):self.evaluate()

    def test_duplicate_check_ids_and_missing_owner_fail(self):
        self.request();self.record['checks']*=2
        with self.assertRaisesRegex(ValueError,'unique'):self.evaluate()
        self.record['checks']=[self.check()];self.record['checks'][0]['owner']=''
        with self.assertRaisesRegex(ValueError,'owner'):self.evaluate()

    def test_schema_validates_starter_without_claiming_it_is_complete(self):
        import jsonschema
        root=Path(__file__).resolve().parents[1]
        schema=json.loads((root/'schemas/fscr-intake.schema.json').read_text())
        starter=json.loads((root/'templates/fscr-intake.json').read_text())
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.validate(starter,schema);jsonschema.validate(self.record,schema)
        self.assertEqual(fscr_intake.assess(starter,{})['grade'],0)

    def test_unknown_fields_and_boolean_call_count_are_rejected(self):
        self.record['extra']='not allowed'
        with self.assertRaises(ValueError):self.evaluate()
        del self.record['extra'];self.record['use']['connectedChecks']=True
        with self.assertRaises(ValueError):self.evaluate()

    def test_review_does_not_infer_semantic_truth_from_real_quotes(self):
        self.record['choice']['evidence']=self.quote('Choice: guidance only.')
        # Deliberately false attribution: semantically this is not decline.
        # A separate reviewer must catch it; quote matching alone cannot.
        self.assertIn('does not infer meaning',self.evaluate()['limit'])
