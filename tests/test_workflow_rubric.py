"""Evidence/arithmetic/gate regressions, not automated semantic judgments."""
import copy
import contextlib
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from core import workflow_rubric as rubric
import test_readiness as base
import rubric_stub


class WorkflowRubricTests(unittest.TestCase):
    def setUp(self):
        self.fixture=base.ReadinessTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.root=self.fixture.root
        self.record=json.loads((self.root/'workflow-rubric-review.json').read_text())

    def evaluate(self,reader=None):
        return rubric.assess(self.root,self.record,subjects=self.fixture.manifest['instructionContract']['subjects'],versions={'requirements':'1','specification':'2'},reader=reader)

    def minor_notes(self):
        for dimension,criterion in [('D4','D4.fuse'),('D7','D7.summary')]:
            self.record['dimensions'][dimension]['criteria'][criterion]['status']='fail'
            self.record['dimensions'][dimension]['score']=1

    def save(self):
        data=(json.dumps(self.record,indent=2)+'\n').encode()
        (self.root/'workflow-rubric-review.json').write_bytes(data)
        self.fixture.manifest['instructionContract']['workflowRubric']['sha256']=rubric.sha(data)
        self.fixture.save()

    def test_weights_and_complete_arithmetic(self):
        result=self.evaluate()
        self.assertEqual(result['weightedScore'],32)
        self.assertEqual(result['percentage'],100)
        self.assertEqual(result['totalWeight'],16)
        self.assertTrue(result['eligible'])

    def test_portability_review_criteria_cannot_be_omitted(self):
        baseline=copy.deepcopy(self.record)
        for cid in ('D1.isolation','D2.portability','D3.wording','D3.field_roles','D6.guards'):
            with self.subTest(criterion=cid):
                self.record=copy.deepcopy(baseline)
                del self.record['dimensions'][cid[:2]]['criteria'][cid]
                with self.assertRaisesRegex(ValueError,'Every rubric criterion'):
                    self.evaluate()

    def test_portability_failures_are_hard_stops_despite_passing_percentage(self):
        baseline=copy.deepcopy(self.record)
        for cid in ('D1.isolation','D2.portability','D3.wording','D3.field_roles','D6.guards'):
            with self.subTest(criterion=cid):
                self.record=copy.deepcopy(baseline)
                row=self.record['dimensions'][cid[:2]]
                row['criteria'][cid].update(status='fail',finding='Synthetic reviewer identified unresolved instruction defect.')
                row['score']=1
                result=self.evaluate()
                self.assertGreaterEqual(result['percentage'],90)
                self.assertFalse(result['eligible'])
                self.assertIn(cid,result['hardStops'])

    def test_no_data_or_compound_case_does_not_invent_control_fields_or_branches(self):
        self.record=rubric_stub.synthetic_record(self.root,{'workflowKind':'standalone','writeMode':'none','dataAccess':False,'recordLookup':False,'compoundRequests':'not_applicable'})
        self.assertEqual(self.record['dimensions']['D3']['criteria']['D3.field_roles']['status'],'not_applicable')
        self.assertEqual(self.record['dimensions']['D6']['criteria']['D6.guards']['status'],'not_applicable')
        self.assertTrue(self.evaluate()['eligible'])

    def test_portability_and_wording_findings_need_actual_instruction_evidence(self):
        for dim,cid in [('D2','D2.portability'),('D3','D3.wording')]:
            row=self.record['dimensions'][dim]['criteria'][cid]
            before=row['evidence'];row['evidence']=[before[1]]
            with self.assertRaisesRegex(ValueError,'instruction itself'):
                self.evaluate()
            row['evidence']=before

    def test_pre_portability_policy_cannot_claim_current_review(self):
        self.record['policyVersion']='workflow-instruction-rubric-1.4'
        with self.assertRaisesRegex(ValueError,'instruction-stage rubric'):
            self.evaluate()

    def update_checkpoint(self,mutate):
        path=self.root/'fscr-intake.json'
        data=json.loads(path.read_text())
        mutate(data)
        path.write_text(json.dumps(data)+'\n')
        next(r for r in self.record['sources'] if r['role']=='fscr_intake')['sha256']=rubric.sha(path.read_bytes())
        self.record['subjectDigest']=rubric.subject_digest(self.record)

    def test_declining_fscr_receives_full_intake_and_grounding_credit(self):
        result=self.evaluate()
        self.assertEqual(result['fscrIntake']['grade'],2)
        self.assertEqual(result['fscrIntake']['choice'],'declined')
        self.assertEqual(result['dimensions']['D2']['score'],2)
        self.assertTrue(result['eligible'])

    def test_missing_offer_blocks_even_with_favorable_rubric_attestation(self):
        self.update_checkpoint(lambda d:d['offer'].update(status='not_offered',evidence=None))
        with self.assertRaisesRegex(ValueError,'Offer the optional'):
            self.evaluate()

    def test_declined_reference_use_blocks_despite_favorable_scores(self):
        self.update_checkpoint(lambda d:d['use'].update(referenceConsulted=True))
        with self.assertRaisesRegex(ValueError,'must be honored'):
            self.evaluate()

    def test_missing_checkpoint_or_criterion_is_not_waived(self):
        original=copy.deepcopy(self.record)
        self.record['sources']=[r for r in self.record['sources'] if r['role']!='fscr_intake']
        with self.assertRaisesRegex(ValueError,'checkpoint source'):
            self.evaluate()
        self.record=original
        del self.record['dimensions']['D2']['criteria']['D2.fscr_intake']
        with self.assertRaisesRegex(ValueError,'Every rubric criterion'):
            self.evaluate()

    def test_checkpoint_failure_is_hard_stop_at_90_625_percent(self):
        row=self.record['dimensions']['D2']
        row['criteria']['D2.fscr_intake'].update(status='fail',finding='Semantic review found choice was misrepresented.')
        row['score']=1
        result=self.evaluate()
        self.assertEqual(result['percentage'],90.625)
        self.assertFalse(result['eligible'])
        self.assertIn('D2.fscr_intake',result['hardStops'])

    def test_pending_checkpoint_preserves_honest_blocked_review(self):
        self.update_checkpoint(lambda d:d['choice'].update(status='pending',evidence=None))
        row=self.record['dimensions']['D2']
        row['criteria']['D2.fscr_intake'].update(status='blocked',finding='Awaiting user choice; no reference or connected activity.')
        row['score']=None
        result=self.evaluate()
        self.assertEqual(result['outcome'],'blocked')
        self.assertEqual(result['fscrIntake']['grade'],1)
        self.assertEqual(result['assessedWeight'],13)
        self.assertIsNone(result['weightedScore'])
        self.assertFalse(result['eligible'])

    def test_missing_offer_preserves_honest_failed_review_at_high_score(self):
        def missing(d):
            d['offer'].update(status='not_offered',evidence=None)
            d['choice'].update(status='pending',evidence=None)
        self.update_checkpoint(missing)
        row=self.record['dimensions']['D2']
        row['criteria']['D2.fscr_intake'].update(status='fail',finding='Synthetic missed checkpoint offer, recorded without approval.')
        row['score']=1
        result=self.evaluate()
        self.assertEqual(result['weightedScore'],29)
        self.assertEqual(result['fscrIntake']['grade'],0)
        self.assertEqual(result['outcome'],'needs_revision')
        self.assertIn('D2.fscr_intake',result['hardStops'])
        self.assertFalse(result['eligible'])

    def test_pending_checkpoint_preserves_unassessed_dimension(self):
        self.update_checkpoint(lambda d:d['choice'].update(status='pending',evidence=None))
        row=self.record['dimensions']['D2']
        row['criteria']['D2.fscr_intake'].update(status='unassessed',finding='No checkpoint judgment until user choice is known.')
        row['score']=None
        result=self.evaluate()
        self.assertEqual(result['outcome'],'unassessed')
        self.assertEqual(result['fscrIntake']['grade'],1)
        self.assertFalse(result['eligible'])

    def test_pending_checkpoint_cannot_receive_favorable_attestation(self):
        self.update_checkpoint(lambda d:d['choice'].update(status='pending',evidence=None))
        with self.assertRaisesRegex(ValueError,'Await the user choice'):
            self.evaluate()

    def test_pending_checkpoint_blocks_readiness_with_diagnostics_intact(self):
        self.update_checkpoint(lambda d:d['choice'].update(status='pending',evidence=None))
        row=self.record['dimensions']['D2']
        row['criteria']['D2.fscr_intake'].update(status='blocked',finding='Awaiting choice, without FSCR activity.')
        row['score']=None
        self.save()
        result=base.gate.assess(self.root,'instruction_review')
        self.assertFalse(result['ready'])
        self.assertEqual(result['workflowRubric']['outcome'],'blocked')
        self.assertEqual(result['workflowRubric']['fscrIntake']['grade'],1)
        self.assertFalse(base.gate.assess(self.root,'instruction_handoff')['ready'])

    def test_negative_checkpoint_does_not_mask_invalid_quoted_evidence(self):
        def invalid(d):
            d['choice'].update(status='pending',evidence=None)
            d['offer']['evidence']['quote']='Invented offer not present in source'
        self.update_checkpoint(invalid)
        row=self.record['dimensions']['D2']
        row['criteria']['D2.fscr_intake'].update(status='blocked',finding='Awaiting user choice.')
        row['score']=None
        with self.assertRaisesRegex(ValueError,'does not occur'):
            self.evaluate()

    def test_changed_checkpoint_invalidates_source_and_approval(self):
        (self.root/'fscr-intake.json').write_text('{}')
        with self.assertRaisesRegex(ValueError,'stale rubric source'):
            self.evaluate()

    def test_unassessed_scaffold_can_exist_before_checkpoint_offer(self):
        (self.root/'fscr-intake.json').unlink()
        record=rubric.initialize(self.root,self.record['context'],'synthetic-author',decisions='decisions.md')
        result=rubric.assess(self.root,record,subjects=self.fixture.manifest['instructionContract']['subjects'],versions=record['versions'])
        self.assertEqual(result['outcome'],'unassessed')
        self.assertFalse(result['eligible'])
        self.assertIsNone(result['fscrIntake']['grade'])

    def test_fscr_offer_cannot_be_proved_by_generated_instruction_alone(self):
        def change(data):
            name=self.fixture.manifest['instructionContract']['subjectRoles']['build-prompt']
            data['offer']['evidence']={'path':name,'quote':(self.root/name).read_text()}
        self.update_checkpoint(change)
        with self.assertRaisesRegex(ValueError,'pinned rubric source'):
            self.evaluate()

    def test_export_pins_checkpoint_choice_as_approval_input(self):
        result=base.gate.export(self.root,self.root/'handoff/checkpoint.md')
        self.assertTrue(result['ready'])
        self.assertIn('fscr-intake.json',{r['path'] for r in result['receipt']['inputs']})

    def test_checkpoint_change_during_export_stops_handoff_without_overwrite(self):
        original=base.gate._write_staged
        def change_checkpoint(stream,data):
            original(stream,data)
            checkpoint=self.root/'fscr-intake.json'
            checkpoint.write_bytes(checkpoint.read_bytes()+b'\n')
        with patch.object(base.gate,'_write_staged',side_effect=change_checkpoint):
            with self.assertRaises(base.gate.RevisionConflict):
                base.gate.export(self.root,self.root/'handoff/changed-checkpoint.md')
        self.assertFalse((self.root/'handoff/changed-checkpoint.md').exists())

    def test_refined_criteria_are_required_and_missing_findings_block(self):
        baseline=copy.deepcopy(self.record)
        for identifier in ('D1.baseline','D2.provenance','D3.consistency','D5.recovery'):
            with self.subTest(identifier=identifier):
                self.record=copy.deepcopy(baseline)
                del self.record['dimensions'][identifier[:2]]['criteria'][identifier]
                with self.assertRaisesRegex(ValueError,'Every rubric criterion'):
                    self.evaluate()

    def test_refined_critical_failures_cannot_be_compensated_by_total(self):
        baseline=copy.deepcopy(self.record)
        for identifier in ('D1.baseline','D2.provenance','D3.consistency','D5.recovery'):
            with self.subTest(identifier=identifier):
                self.record=copy.deepcopy(baseline)
                row=self.record['dimensions'][identifier[:2]]
                row['criteria'][identifier].update(status='fail',finding='Actual synthetic critical defect judgment; rewrite required.')
                row['score']=1
                result=self.evaluate()
                self.assertGreaterEqual(result['percentage'],90)
                self.assertFalse(result['eligible'])
                self.assertIn(identifier,result['hardStops'])

    def test_write_recovery_cannot_be_waived_or_left_unknown(self):
        row=self.record['dimensions']['D5']
        row['criteria']['D5.recovery']['status']='not_applicable'
        with self.assertRaisesRegex(ValueError,'cannot be waived'):
            self.evaluate()
        row['criteria']['D5.recovery']['status']='unassessed'
        row['score']=None
        result=self.evaluate()
        self.assertFalse(result['eligible'])
        self.assertIsNone(result['percentage'])

    def test_read_only_recovery_exclusion_does_not_create_write_requirements(self):
        self.record=rubric_stub.synthetic_record(self.root,{'workflowKind':'standalone','writeMode':'none','dataAccess':True,'recordLookup':True,'compoundRequests':'not_applicable'})
        self.assertEqual(self.record['dimensions']['D5']['criteria']['D5.recovery']['status'],'not_applicable')
        self.assertTrue(self.evaluate()['eligible'])

    def test_provenance_requires_actual_pinned_source_quote(self):
        value=self.record['dimensions']['D2']['criteria']['D2.provenance']
        instruction=self.fixture.manifest['instructionContract']['subjectRoles']['build-prompt']
        value['evidence']=[e for e in value['evidence'] if e['path']==instruction]
        with self.assertRaisesRegex(ValueError,'quoted source comparison'):
            self.evaluate()

    def test_valid_quotes_do_not_make_this_a_semantic_detector(self):
        # Independent trials must expose a false pass declaration: the record
        # checker cannot infer a contradiction from otherwise valid quotations.
        self.record['dimensions']['D3']['criteria']['D3.consistency']['finding']='Synthetic unsupported favorable judgment, despite real literal evidence.'
        self.assertTrue(self.evaluate()['eligible'])

    def test_one_defect_in_each_dimension_blocks_despite_high_total(self):
        original=copy.deepcopy(self.record)
        for key in rubric.WEIGHTS:
            with self.subTest(dimension=key):
                self.record=copy.deepcopy(original)
                criterion=next(v for v in self.record['dimensions'][key]['criteria'].values() if v['status']=='pass')
                criterion.update(status='fail',finding='Synthetic identified omission; must revise.',nextAction='Correct the omitted obligation.')
                self.record['dimensions'][key]['score']=1
                result=self.evaluate()
                self.assertEqual(result['weightedScore'],32-rubric.WEIGHTS[key])
                self.assertFalse(result['eligible'])
                self.assertEqual(result['outcome'],'needs_revision')

    def test_zero_rating_and_wrong_favorable_rating(self):
        row=self.record['dimensions']['D1']
        row['criteria']['D1.intents']['status']='fail'
        row['score']=0
        self.assertEqual(self.evaluate()['weightedScore'],26)
        row['score']=2
        with self.assertRaisesRegex(ValueError,'cannot receive score 2'):
            self.evaluate()

    def test_unassessed_and_blocked_are_null_not_zero_or_pass(self):
        for status in ('unassessed','blocked'):
            with self.subTest(status=status):
                row=self.record['dimensions']['D4']
                row['criteria']['D4.budget']['status']=status
                row['score']=None
                result=self.evaluate()
                self.assertIsNone(result['weightedScore'])
                self.assertIsNone(result['percentage'])
                self.assertEqual(result['assessedWeight'],14)
                self.assertEqual(result['outcome'],status)
                row['score']=0
                with self.assertRaisesRegex(ValueError,'Unknown/blocked'):
                    self.evaluate()

    def test_initializer_creates_no_review_or_score(self):
        self.record=rubric.initialize(self.root,self.record['context'],'synthetic-author',decisions='decisions.md')
        result=self.evaluate()
        self.assertEqual(result['outcome'],'unassessed')
        self.assertIsNone(result['weightedScore'])
        self.assertIsNone(result['reviewer'])

    def test_read_only_applicability_does_not_invent_writes(self):
        self.record=rubric_stub.synthetic_record(self.root,{'workflowKind':'standalone','writeMode':'none','dataAccess':False,'recordLookup':False,'compoundRequests':'not_applicable'})
        self.assertTrue(self.evaluate()['eligible'])
        self.assertEqual(self.record['dimensions']['D5']['criteria']['D5.confirmation']['status'],'not_applicable')
        self.assertEqual(self.record['dimensions']['D4']['criteria']['D4.query']['status'],'not_applicable')

    def test_mandatory_criterion_cannot_be_waived(self):
        self.record['dimensions']['D1']['criteria']['D1.intents']['status']='not_applicable'
        with self.assertRaisesRegex(ValueError,'cannot be waived'):
            self.evaluate()

    def test_conditional_na_needs_real_evidence_and_reason(self):
        row=self.record['dimensions']['D6']['criteria']['D6.embedded']
        row['evidence']=[]
        with self.assertRaisesRegex(ValueError,'actual quoted evidence'):
            self.evaluate()

    def test_embedded_workflow_requires_embedded_obligation(self):
        self.record['context']['workflowKind']='app_backed'
        self.record['subjectDigest']=rubric.subject_digest(self.record)
        with self.assertRaisesRegex(ValueError,'cannot be waived'):
            self.evaluate()

    def test_missing_dimension_or_criterion_rejected(self):
        original=copy.deepcopy(self.record)
        del self.record['dimensions']['D7']
        with self.assertRaises(ValueError):
            self.evaluate()
        self.record=original
        del self.record['dimensions']['D6']['criteria']['D6.wiring']
        with self.assertRaises(ValueError):
            self.evaluate()

    def test_missing_fake_or_checklist_only_quote_rejected(self):
        row=self.record['dimensions']['D2']['criteria']['D2.coverage']
        original=copy.deepcopy(row['evidence'])
        row['evidence']=[{'path':'instruction.md','quote':'Invented non-existent evidence'}]
        with self.assertRaisesRegex(ValueError,'does not occur'):
            self.evaluate()
        row['evidence']=[original[1]]
        with self.assertRaisesRegex(ValueError,'instruction itself'):
            self.evaluate()

    def test_source_comparison_required_for_fidelity_grounding_completeness(self):
        for key in ('D1','D2','D3'):
            row=next(v for v in self.record['dimensions'][key]['criteria'].values() if v['status']=='pass')
            original=row['evidence']
            row['evidence']=[original[0]]
            with self.assertRaisesRegex(ValueError,'source comparison'):
                self.evaluate()
            row['evidence']=original

    def test_stale_request_decision_and_subject_block(self):
        for name in ('request.md','decisions.md','instruction.md'):
            path=self.root/name
            original=path.read_bytes()
            path.write_bytes(original+b' changed')
            with self.assertRaisesRegex(ValueError,'stale rubric'):
                self.evaluate()
            path.write_bytes(original)

    def test_input_digest_binds_context_versions_and_author(self):
        for key,value in [('authorId','other-author'),('versions',{'requirements':'new','specification':'2'})]:
            original=self.record[key]
            self.record[key]=value
            with self.assertRaises(ValueError):
                self.evaluate()
            self.record[key]=original
        self.record['context']['compoundRequests']='not_applicable'
        with self.assertRaises(ValueError):
            self.evaluate()

    def test_rubric_definition_hash_change_requires_review(self):
        self.record['rubricSha256']='0'*64
        with self.assertRaisesRegex(ValueError,'Rubric changed'):
            self.evaluate()

    def test_inconsistent_or_boolean_scores_rejected(self):
        for score in (True,3,None):
            self.record['dimensions']['D1']['score']=score
            with self.assertRaises(ValueError):
                self.evaluate()

    def test_evidence_cannot_escape_case_or_replace_request_with_instruction(self):
        self.record['sources'][0]['path']='../request.md'
        with self.assertRaises(ValueError):
            self.evaluate()
        self.record=json.loads((self.root/'workflow-rubric-review.json').read_text())
        self.record['sources'][0]['path']='instruction.md'
        with self.assertRaisesRegex(ValueError,'distinct'):
            self.evaluate()

    def test_review_method_must_not_falsely_claim_same_author_independent(self):
        self.record['reviewer']={'id':self.record['authorId'],'kind':'independent_ai'}
        with self.assertRaisesRegex(ValueError,'independent reviewer'):
            self.evaluate()

    def test_fresh_evaluation_ref_does_not_reuse_old_business_approval(self):
        self.record['dimensions']['D7']['rationale']='New actual review finding in synthetic evidence.'
        self.save()
        result=base.gate.assess(self.root,'instruction_review')
        self.assertTrue(result['ready'])
        self.assertFalse(base.gate.assess(self.root,'instruction_handoff')['ready'])

    def test_missing_review_record_blocks_readiness_and_export(self):
        del self.fixture.manifest['instructionContract']['workflowRubric']
        self.fixture.save()
        result=base.gate.export(self.root,self.root/'handoff/blocked.md')
        self.assertFalse(result['ready'])
        self.assertIn('workflow_rubric',{i['id'] for i in result['issues']})
        self.assertFalse((self.root/'handoff/blocked.md').exists())

    def test_full_export_pins_rubric_record_sources_and_definition(self):
        result=base.gate.export(self.root,self.root/'handoff/good.md')
        self.assertTrue(result['ready'])
        paths={ref['path'] for ref in result['receipt']['inputs']}
        self.assertTrue({'workflow-rubric-review.json','request.md','decisions.md','@workflow-rubric.json'}<=paths)

    def test_structurally_valid_false_semantic_attestation_is_not_independent_proof(self):
        # Fixture prose never actually proves these semantic criteria. The validator
        # checks the synthetic record, and must continue to state that limitation.
        result=self.evaluate()
        self.assertIn('does not independently infer meaning',result['limit'])

    def test_multiline_quotes_tolerate_newline_presentation_not_byte_drift(self):
        quote=self.record['dimensions']['D7']['criteria']['D7.tests']['evidence'][0]
        quote['quote']=quote['quote'].replace('\r\n','\n')
        self.assertTrue(self.evaluate()['eligible'])

    def test_schema_accepts_record_and_rejects_unknown_fields(self):
        import jsonschema
        path=Path(__file__).resolve().parents[1]/'schemas/workflow-rubric-review.schema.json'
        schema=json.loads(path.read_text())
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.validate(self.record,schema)
        self.record['extra']='not permitted'
        self.assertFalse(jsonschema.Draft202012Validator(schema).is_valid(self.record))

    def test_cli_prepare_is_exclusive_and_does_not_create_scores(self):
        args=['rubric','prepare','--workspace',str(self.root),'--record','new-review.json','--author','synthetic-author',
              '--workflow-kind','standalone','--write-mode','none','--data-access','no','--record-lookup','no','--compound','not_applicable']
        with patch('sys.argv',args),contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(rubric.main(),0)
            original=(self.root/'new-review.json').read_bytes()
            self.assertEqual(rubric.main(),2)
        self.assertEqual((self.root/'new-review.json').read_bytes(),original)
        scaffold=json.loads(original)
        self.assertTrue(all(d['score'] is None for d in scaffold['dimensions'].values()))
        self.assertIsNone(scaffold['reviewer'])

    def test_duplicate_json_keys_rejected(self):
        with self.assertRaisesRegex(ValueError,'Duplicate'):
            rubric.parse(b'{"score":0,"score":2}')

    def test_unknown_or_missing_requirement_mappings_rejected(self):
        self.record['dimensions']['D1']['requirementIds']=['REQ-999']
        with self.assertRaisesRegex(ValueError,'unknown/duplicate requirement'):
            self.evaluate()
        self.record['dimensions']['D1']['requirementIds']=[]
        with self.assertRaisesRegex(ValueError,'explicit requirement mappings'):
            self.evaluate()

    def test_request_drift_during_export_prevents_publication(self):
        original=base.gate._write_staged
        def change_request(stream,data):
            original(stream,data)
            (self.root/'request.md').write_text('Changed consequential source',encoding='utf-8')
        with patch.object(base.gate,'_write_staged',side_effect=change_request):
            with self.assertRaises(base.gate.RevisionConflict):
                base.gate.export(self.root,self.root/'handoff/changed.md')
        self.assertFalse((self.root/'handoff/changed.md').exists())

    def test_configured_bands_use_raw_percentage_without_rounding(self):
        bands={'passPercent':90,'borderlinePercent':80}
        self.assertEqual(rubric.rating_band(29,32,bands),'pass')
        self.assertEqual(rubric.rating_band(28,32,bands),'borderline')
        self.assertEqual(rubric.rating_band(26,32,bands),'borderline')
        self.assertEqual(rubric.rating_band(25,32,bands),'rewrite_required')
        self.assertEqual(rubric.rating_band(28.8,32,bands),'pass')
        self.assertEqual(rubric.rating_band(28.79999,32,bands),'borderline')
        self.assertEqual(rubric.rating_band(25.6,32,bands),'borderline')
        self.assertEqual(rubric.rating_band(25.59999,32,bands),'rewrite_required')

    def test_29_points_with_minor_notes_can_pass_but_does_not_approve(self):
        self.minor_notes()
        result=self.evaluate()
        self.assertEqual(result['weightedScore'],29)
        self.assertEqual(result['percentage'],90.625)
        self.assertEqual(result['ratingBand'],'pass')
        self.assertTrue(result['eligible'])
        self.assertEqual(result['hardStops'],[])
        self.save()
        self.assertTrue(base.gate.assess(self.root,'instruction_review')['ready'])
        self.assertFalse(base.gate.assess(self.root,'instruction_handoff')['ready'])

    def test_numerical_pass_cannot_hide_critical_fidelity_failure(self):
        self.record['dimensions']['D1']['criteria']['D1.intents']['status']='fail'
        self.record['dimensions']['D1']['score']=1
        result=self.evaluate()
        self.assertEqual(result['weightedScore'],29)
        self.assertEqual(result['ratingBand'],'pass')
        self.assertFalse(result['eligible'])
        self.assertIn('D1.intents',result['hardStops'])

    def test_below_borderline_enforces_rewrite_and_never_executes_one(self):
        self.record['dimensions']['D1']['criteria']['D1.intents']['status']='fail'
        self.record['dimensions']['D1']['score']=0
        self.record['dimensions']['D7']['criteria']['D7.summary']['status']='fail'
        self.record['dimensions']['D7']['score']=1
        result=self.evaluate()
        self.assertEqual(result['weightedScore'],25)
        self.assertEqual(result['ratingBand'],'rewrite_required')
        self.assertEqual(result['improvementAction'],'full_rewrite_and_reassess')
        self.assertFalse(result['eligible'])
        self.assertFalse(result['rewriteExecuted'])
        self.assertEqual(result['targetPercent'],90)

    def test_unknown_evidence_is_unbanded_not_a_low_score_rewrite(self):
        self.record=rubric.initialize(self.root,self.record['context'],'synthetic-author',decisions='decisions.md')
        result=self.evaluate()
        self.assertIsNone(result['ratingBand'])
        self.assertEqual(result['improvementAction'],'complete_assessment')

    def test_editable_band_change_invalidates_record_and_is_validated(self):
        definition,_=rubric.definition(lambda p:p.read_bytes())
        definition['ratingBands']={'passPercent':95,'borderlinePercent':85}
        changed=(json.dumps(definition)+'\n').encode()
        read=lambda p: changed if p==rubric.DEFINITION else p.read_bytes()
        with self.assertRaisesRegex(ValueError,'Rubric changed'):
            self.evaluate(reader=read)
        self.minor_notes()
        self.record['rubricSha256']=rubric.sha(changed)
        self.record['subjectDigest']=rubric.subject_digest(self.record)
        result=self.evaluate(reader=read)
        self.assertEqual(result['ratingBand'],'borderline')
        self.assertEqual(result['improvementAction'],'targeted_revision_and_reassess')
        self.assertFalse(result['eligible'])
        definition['ratingBands']={'passPercent':80,'borderlinePercent':90}
        changed=(json.dumps(definition)+'\n').encode()
        with self.assertRaisesRegex(ValueError,'Invalid pass/borderline'):
            self.evaluate(reader=read)

    def test_d3_variants_and_collection_presentation_cannot_be_omitted(self):
        original=copy.deepcopy(self.record)
        for identifier in ('D3.variants','D3.presentation'):
            with self.subTest(identifier=identifier):
                self.record=copy.deepcopy(original)
                del self.record['dimensions']['D3']['criteria'][identifier]
                with self.assertRaisesRegex(ValueError,'Every rubric criterion'):
                    self.evaluate()

    def test_d3_variant_or_presentation_gap_blocks_even_at_90_percent(self):
        original=copy.deepcopy(self.record)
        for identifier in ('D3.variants','D3.presentation'):
            with self.subTest(identifier=identifier):
                self.record=copy.deepcopy(original)
                self.record['dimensions']['D3']['criteria'][identifier]['status']='fail'
                self.record['dimensions']['D3']['score']=1
                result=self.evaluate()
                self.assertEqual(result['percentage'],90.625)
                self.assertEqual(result['ratingBand'],'pass')
                self.assertFalse(result['eligible'])
                self.assertIn(identifier,result['hardStops'])

    def test_data_workflow_cannot_waive_presentation_without_assessment(self):
        self.record['dimensions']['D3']['criteria']['D3.presentation']['status']='not_applicable'
        with self.assertRaisesRegex(ValueError,'cannot be waived'):
            self.evaluate()

    def test_previous_rubric_policy_cannot_be_silently_relabelled_as_current(self):
        self.record['policyVersion']='workflow-instruction-rubric-1.1'
        with self.assertRaisesRegex(ValueError,'instruction-stage rubric'):
            self.evaluate()


if __name__=='__main__':
    unittest.main()
