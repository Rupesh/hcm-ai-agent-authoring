"""Assertion proof-record regressions; no semantic or native execution."""
import copy
import hashlib
import json
import unittest
from core import app_assertions
import app_rubric_stub
import test_experience_contract


class AppAssertionsTests(unittest.TestCase):
    def setUp(self):
        self.cases=[{'id':'AT-001a','requirementIds':['REQ-001','REQ-002'], 'expected':['Exact observable outcome.'],
                     'assertions':[{'id':'AT-001a-A1','expected':'Exact observable outcome.',
                         'requirementIds':['REQ-001','REQ-002'], 'mappingRationales':{'REQ-001':'Defines this scope.','REQ-002':'Defines this outcome.'}}]}]
        self.document='## AT-001a — success\n\n### AT-001a-A1\n\nRequirements: REQ-001, REQ-002.\n\nExpected: Exact observable outcome.\n\nMapping REQ-001: Defines this scope.\n\nMapping REQ-002: Defines this outcome.\n'

    def assess(self):return app_assertions.assess(self.cases,{'REQ-001','REQ-002'},self.document)

    def test_explicit_multi_requirement_assertion_and_no_mutation(self):
        before=copy.deepcopy(self.cases)
        self.assertEqual(self.assess()['assertions'],1)
        self.assertEqual(self.cases,before)

    def test_case_tags_alone_do_not_pass(self):
        del self.cases[0]['assertions']
        with self.assertRaisesRegex(ValueError,'explicit assertion'):self.assess()

    def test_expected_and_document_drift_rejected(self):
        self.cases[0]['assertions'][0]['expected']='Changed.'
        with self.assertRaisesRegex(ValueError,'outcomes must match'):self.assess()
        self.cases[0]['expected']=['Changed.']
        with self.assertRaisesRegex(ValueError,'differs from pinned'):self.assess()

    def test_every_supporting_requirement_needs_rationale(self):
        del self.cases[0]['assertions'][0]['mappingRationales']['REQ-002']
        with self.assertRaisesRegex(ValueError,'own rationale'):self.assess()

    def test_unused_case_tag_unknown_id_and_orphan_assertion_rejected(self):
        original=copy.deepcopy(self.cases)
        self.cases[0]['requirementIds']=['REQ-001']
        with self.assertRaisesRegex(ValueError,'union'):self.assess()
        self.cases=copy.deepcopy(original)
        self.cases[0]['assertions'][0]['requirementIds']=['REQ-999']
        with self.assertRaisesRegex(ValueError,'unknown/duplicate'):self.assess()
        self.cases=copy.deepcopy(original)
        self.document+='\n### AT-999-A1\n'
        with self.assertRaisesRegex(ValueError,'Unplanned'):self.assess()

    def test_wrong_case_cannot_supply_assertion_evidence(self):
        self.document=self.document.replace('## AT-001a','## AT-002')
        with self.assertRaisesRegex(ValueError,'matching App acceptance case'):self.assess()

    def readiness_fixture(self):
        fixture=test_experience_contract.ExperienceTests();fixture.setUp();self.addCleanup(fixture.doCleanups)
        cases=[];sections=[]
        for i,kind in enumerate(('successful_request','missing_information','scope_or_access_boundary','dependency_failure'),1):
            cid='AT-'+str(i).zfill(3);aid=cid+'-A1';expected='Observable scoped result.';reason='Defines this synthetic scoped behavior.'
            cases.append({'id':cid,'kind':kind,'input':'Synthetic request.','requirementIds':['REQ-001'],'expected':[expected],
                'execution':{'status':'not_run','evidence':[]},'assertions':[{'id':aid,'expected':expected,'requirementIds':['REQ-001'],'mappingRationales':{'REQ-001':reason}}]})
            sections.append('## '+cid+' — '+kind+'\n\n### '+aid+'\n\nRequirements: REQ-001.\n\nExpected: '+expected+'\n\nMapping REQ-001: '+reason+'\n')
        original=(fixture.root/'tests.md').read_text(encoding='utf-8')
        (fixture.root/'tests.md').write_text(original+'\n'+'\n'.join(sections),encoding='utf-8')
        (fixture.root/'cases.json').write_text(json.dumps({'cases':cases}),encoding='utf-8')
        fixture.fixture.manifest['instructionContract']['casePlan']={'path':'cases.json','sha256':hashlib.sha256((fixture.root/'cases.json').read_bytes()).hexdigest()}
        fixture.fixture.refresh()
        app_rubric_stub.attach(fixture.root,fixture.fixture.manifest,fixture.value)
        fixture.fixture.save()
        return fixture,cases

    def test_readiness_extension_rejects_missing_assertion_rationale(self):
        fixture,cases=self.readiness_fixture()
        fixture.fixture.manifest['instructionContract']['assertionChecks']={'policyVersion':app_assertions.POLICY}
        fixture.fixture.save()
        self.assertTrue(fixture.review()['ready'])
        self.assertEqual(fixture.review()['instructionQuality']['assertionChecks']['assertions'],4)
        cases[0]['assertions'][0]['mappingRationales']={}
        (fixture.root/'cases.json').write_text(json.dumps({'cases':cases}),encoding='utf-8')
        fixture.fixture.manifest['instructionContract']['casePlan']['sha256']=hashlib.sha256((fixture.root/'cases.json').read_bytes()).hexdigest()
        fixture.fixture.save()
        self.assertFalse(fixture.review()['ready'])

    def test_enabling_extension_invalidates_earlier_approval(self):
        fixture,cases=self.readiness_fixture();fixture.approve()
        gate=test_experience_contract.gate
        self.assertEqual(gate.assess(fixture.root)['marker'],'INSTRUCTION_COMPLETE')
        fixture.fixture.manifest['instructionContract']['assertionChecks']={'policyVersion':app_assertions.POLICY}
        fixture.fixture.save()
        self.assertTrue(fixture.review()['ready'])
        self.assertEqual(gate.assess(fixture.root)['marker'],'INSTRUCTION_AWAITING_APPROVAL')
