"""Synthetic offline App scoring, binding and readiness regressions; no Oracle calls."""
import copy
import contextlib
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from core import app_rubric as rubric
import app_rubric_stub
import test_experience_contract as experience_tests


class AppRubricTests(unittest.TestCase):
    def setUp(self):
        self.case = experience_tests.ExperienceTests()
        self.case.setUp()
        self.addCleanup(self.case.doCleanups)
        self.root = self.case.root
        self.fixture = self.case.fixture
        self.record = json.loads((self.root / 'app-instruction-rubric.json').read_text(encoding='utf-8'))

    def assess(self, stage='instruction'):
        manifest = self.fixture.manifest
        contract = manifest['instructionContract'] if stage == 'instruction' else manifest['buildContract']
        return rubric.assess(self.root, self.record, subjects=contract['subjects'], versions=manifest['versions'],
                             stage=stage, experience=self.case.value)

    def save(self, stage='instruction'):
        contract = self.fixture.manifest['instructionContract'] if stage == 'instruction' else self.fixture.manifest['buildContract']
        ref = contract['appRubric']
        data = (json.dumps(self.record, indent=2) + '\n').encode('utf-8')
        (self.root / ref['path']).write_bytes(data)
        ref['sha256'] = rubric.sha(data)
        self.fixture.save()

    def defect(self, dimension, severity='minor'):
        row = self.record['dimensions'][dimension]
        criterion = row['criteria']['D7.lean'] if dimension == 'D7' else next(iter(row['criteria'].values()))
        criterion['status'] = 'partial'
        row['score'] = 1
        self.record['findings'].append({'id': 'F-' + dimension, 'dimension': dimension, 'severity': severity,
            'status': 'open', 'introducedVersion': '1', 'closedVersion': None, 'owner': 'synthetic reviewer',
            'nextAction': 'Repair and verify.', 'evidence': []})

    def build(self):
        self.case.approve()
        self.fixture.approve_build()
        self.record = app_rubric_stub.attach(self.root, self.fixture.manifest, self.case.value, 'build')
        self.fixture.manifest['buildReview']['subjectDigest'] = experience_tests.gate.build_subject_digest(self.root, self.fixture.state, self.fixture.manifest)
        self.fixture.save()

    def test_full_score_and_declined_fscr_are_eligible_not_approved(self):
        result = self.assess()
        self.assertEqual((result['weightedScore'], result['weightedMaximum']), (50, 50))
        self.assertTrue(result['eligible'])
        self.assertIn('D4.writes', result['excludedCriteria'])
        self.assertEqual(experience_tests.gate.assess(self.root)['marker'], 'INSTRUCTION_AWAITING_APPROVAL')

    def test_each_hard_gate_blocks_even_at_100_percent(self):
        baseline = copy.deepcopy(self.record)
        for key in rubric.GATES:
            with self.subTest(key=key):
                self.record = copy.deepcopy(baseline)
                self.record['gates'][key]['status'] = 'fail'
                self.record['findings'].append({'id': 'G-' + key, 'dimension': 'D9', 'severity': 'critical',
                    'status': 'open', 'introducedVersion': '1', 'closedVersion': None, 'owner': 'synthetic owner',
                    'nextAction': 'Resolve failed gate.', 'evidence': []})
                result = self.assess()
                self.assertEqual(result['percentage'], 100)
                self.assertEqual(result['outcome'], 'blocked')

    def test_missing_gate_and_missing_dimension_are_invalid(self):
        del self.record['gates']['platform_safety']
        with self.assertRaisesRegex(ValueError, 'hard gates'):
            self.assess()

    def test_critical_and_major_block_high_scores(self):
        for severity in ('critical', 'major'):
            self.record['findings'] = []
            self.defect('D7', severity)
            result = self.assess()
            self.assertEqual(result['percentage'], 96)
            self.assertEqual(result['outcome'], 'blocked')

    def test_exact_90_band_does_not_waive_mandatory_criteria(self):
        self.defect('D1')
        self.defect('D5')
        self.assertEqual(self.assess()['percentage'], 90)
        self.assertFalse(self.assess()['eligible'])
        self.defect('D7')
        self.assertEqual(self.assess()['ratingBand'], 'borderline')
        self.assertFalse(self.assess()['eligible'])

    def test_below_80_requires_rewrite(self):
        for key in ('D1', 'D2', 'D3', 'D4'):
            self.defect(key)
        self.assertEqual(self.assess()['improvementAction'], 'full_rewrite_and_reassess')

    def test_unknown_cannot_be_scored_or_passed(self):
        row = self.record['dimensions']['D8']
        next(iter(row['criteria'].values()))['status'] = 'unassessed'
        with self.assertRaisesRegex(ValueError, 'Unknown'):
            self.assess()
        row['score'] = None
        self.assertIsNone(self.assess()['weightedScore'])
        self.assertFalse(self.assess()['eligible'])

    def test_applicable_security_cannot_be_waived(self):
        next(iter(self.record['dimensions']['D5']['criteria'].values()))['status'] = 'not_applicable'
        with self.assertRaisesRegex(ValueError, 'cannot be waived'):
            self.assess()

    def test_mandatory_portability_and_budget_defects_stop_at_high_score(self):
        baseline = copy.deepcopy(self.record)
        for cid in ('D1.isolation', 'D2.portability', 'D3.wording', 'D3.field_roles', 'D4.guards', 'D7.budget', 'D10.traceability'):
            self.record = copy.deepcopy(baseline)
            dimension = cid.split('.')[0]
            self.record['dimensions'][dimension]['criteria'][cid]['status'] = 'fail'
            self.record['dimensions'][dimension]['score'] = 1
            self.record['findings'].append({'id': cid, 'dimension': dimension, 'severity': 'minor', 'status': 'open',
                'introducedVersion': '1', 'closedVersion': None, 'owner': 'synthetic reviewer', 'nextAction': 'Repair.', 'evidence': []})
            result = self.assess()
            self.assertGreaterEqual(result['percentage'], 90)
            self.assertFalse(result['eligible'])
            self.assertIn(cid, result['mandatoryCriterionStops'])

    def test_business_review_quote_cannot_replace_instruction_evidence(self):
        row = self.record['dimensions']['D1']['criteria']['D1.scope']
        row['evidence'][0] = {'path': 'business.md', 'quote': (self.root / 'business.md').read_text(encoding='utf-8')}
        with self.assertRaisesRegex(ValueError, 'actual instruction/design'):
            self.assess()

    def test_generated_experience_cannot_replace_business_source_comparison(self):
        row = self.record['dimensions']['D1']['criteria']['D1.scope']
        row['evidence'][1] = {'path': 'experience.json', 'quote': 'record_scope'}
        with self.assertRaisesRegex(ValueError, 'original/decision/reference'):
            self.assess()

    def test_generated_experience_cannot_be_relabelled_reference(self):
        self.record['sourceRoles']['experience.json'] = 'reference'
        with self.assertRaisesRegex(ValueError, 'generated experience'):
            self.assess()

    def test_generated_source_alias_cannot_become_business_evidence(self):
        ref = next(r for r in self.record['sources'] if r['path'] == 'experience.json')
        self.record['sources'].append({**ref, 'path': './experience.json'})
        self.record['sourceRoles']['./experience.json'] = 'reference'
        self.record['subjectDigest'] = rubric.digest(self.record)
        with self.assertRaisesRegex(ValueError, 'Evidence aliases'):
            self.assess()

    def test_checkpoint_cannot_cite_itself_or_generated_document(self):
        for path, quote in [('fscr-intake.json', 'schemaVersion'), ('instruction.md', 'Record scope:')]:
            baseline = copy.deepcopy(self.record)
            checkpoint_path = self.root / 'fscr-intake.json'
            original = checkpoint_path.read_bytes()
            value = json.loads(original)
            value['choice']['evidence'] = {'path': path, 'quote': quote}
            checkpoint_path.write_text(json.dumps(value), encoding='utf-8')
            next(r for r in self.record['sources'] if r['path'] == checkpoint_path.name)['sha256'] = rubric.sha(checkpoint_path.read_bytes())
            with self.assertRaisesRegex(ValueError, 'pinned rubric source'):
                self.assess()
            checkpoint_path.write_bytes(original)
            self.record = baseline

    def test_obsolete_requirement_in_request_does_not_expand_current_ids(self):
        path = self.root / 'request.md'
        path.write_text(path.read_text(encoding='utf-8') + '\n| REQ-999 | Superseded request example |\n', encoding='utf-8')
        next(r for r in self.record['sources'] if r['path'] == path.name)['sha256'] = rubric.sha(path.read_bytes())
        self.record['dimensions']['D1']['requirementIds'] = ['REQ-999']
        with self.assertRaisesRegex(ValueError, 'Unknown/duplicate'):
            self.assess()

    def test_policy_bands_are_validated_and_used(self):
        for points, expected in [(45, 'pass'), (44, 'borderline'), (39, 'rewrite_required')]:
            self.assertEqual(rubric.common.rating_band(points, 50, {'passPercent': 90, 'borderlinePercent': 80}), expected)
        def reader(path):
            data = path.read_bytes()
            if path == rubric.DEFINITION:
                policy = json.loads(data)
                policy['ratingBands'] = {'passPercent': 70, 'borderlinePercent': 80}
                return json.dumps(policy).encode('utf-8')
            return data
        with self.assertRaisesRegex(ValueError, 'rating bands'):
            rubric.definition(reader)
        self.defect('D7')
        policy = json.loads(rubric.DEFINITION.read_bytes())
        policy['ratingBands'] = {'passPercent': 98, 'borderlinePercent': 90}
        changed = json.dumps(policy).encode('utf-8')
        self.record['rubricSha256'] = rubric.sha(changed)
        self.record['subjectDigest'] = rubric.digest(self.record)
        result = rubric.assess(self.root, self.record,
            subjects=self.fixture.manifest['instructionContract']['subjects'], versions=self.fixture.manifest['versions'],
            stage='instruction', experience=self.case.value,
            reader=lambda path: changed if path == rubric.DEFINITION else path.read_bytes())
        self.assertEqual((result['percentage'], result['ratingBand']), (96, 'borderline'))
        self.assertFalse(result['eligible'])

    def test_quotes_and_fingerprints_fail_closed(self):
        self.record['gates']['grounding']['evidence'][0]['quote'] = 'Text absent from pinned source'
        with self.assertRaisesRegex(ValueError, 'quote not found'):
            self.assess()

    def test_source_change_invalidates_readiness_without_rehash(self):
        (self.root / 'decisions.md').write_text('Changed business rule', encoding='utf-8')
        result = self.case.review()
        self.assertFalse(result['ready'])
        self.assertIn('app_rubric', {i['id'] for i in result['issues']})

    def test_missing_rubric_blocks_legacy_app_without_migrating(self):
        del self.fixture.manifest['instructionContract']['appRubric']
        self.fixture.save()
        before = (self.root / 'readiness.json').read_bytes()
        self.assertFalse(self.case.review()['ready'])
        self.assertEqual(before, (self.root / 'readiness.json').read_bytes())

    def test_changed_review_invalidates_existing_instruction_approval(self):
        self.case.approve()
        self.record['gates']['grounding']['finding'] = 'New actual synthetic review note'
        self.save()
        self.assertTrue(self.case.review()['ready'])
        self.assertEqual(experience_tests.gate.assess(self.root)['marker'], 'INSTRUCTION_AWAITING_APPROVAL')

    def test_stage_cannot_be_substituted(self):
        self.record['stage'] = 'build'
        with self.assertRaisesRegex(ValueError, 'separate'):
            self.assess()

    def test_declined_fscr_use_is_rejected(self):
        path = self.root / 'fscr-intake.json'
        value = json.loads(path.read_text(encoding='utf-8'))
        value['use']['referenceConsulted'] = True
        path.write_text(json.dumps(value), encoding='utf-8')
        next(r for r in self.record['sources'] if r['path'] == path.name)['sha256'] = rubric.sha(path.read_bytes())
        self.record['subjectDigest'] = rubric.digest(self.record)
        with self.assertRaisesRegex(ValueError, 'FSCR intake choice'):
            self.assess()

    def test_reference_only_with_no_calls_receives_full_credit(self):
        path = self.root / 'fscr-intake.json'
        value = json.loads(path.read_text(encoding='utf-8'))
        value['choice']['status'] = 'reference_only'
        value['use']['referenceConsulted'] = True
        decision = self.root / 'decisions.md'
        guidance = 'Synthetic guidance-only choice: consult reference guidance without connected calls.'
        decision.write_text(decision.read_text(encoding='utf-8') + '\n' + guidance, encoding='utf-8')
        value['choice']['evidence'] = {'path': decision.name, 'quote': guidance}
        path.write_text(json.dumps(value), encoding='utf-8')
        next(r for r in self.record['sources'] if r['path'] == decision.name)['sha256'] = rubric.sha(decision.read_bytes())
        next(r for r in self.record['sources'] if r['path'] == path.name)['sha256'] = rubric.sha(path.read_bytes())
        self.record['subjectDigest'] = rubric.digest(self.record)
        self.assertTrue(self.assess()['eligible'])

    def test_new_scaffold_is_unassessed(self):
        self.record = rubric.prepare(self.root, 'instruction', self.record['subjects'], self.record['versions'], self.record['sources'], 'synthetic-author')
        result = self.assess()
        self.assertIsNone(result['weightedScore'])
        self.assertFalse(result['eligible'])

    def test_separate_build_record_required_and_native_view_binding_works(self):
        self.build()
        self.assertTrue(self.assess('build')['eligible'])
        self.assertTrue(experience_tests.gate.assess(self.root, 'build')['ready'])
        del self.fixture.manifest['buildContract']['appRubric']
        self.fixture.save()
        self.assertFalse(experience_tests.gate.assess(self.root, 'build')['ready'])

    def test_named_build_gap_and_missing_binding_do_not_pass(self):
        self.build()
        for bindings in ([], [{**self.record['bindings'][0], 'status': 'gap'}]):
            self.record['bindings'] = bindings
            with self.assertRaisesRegex(ValueError, 'bindings block'):
                self.assess('build')

    def test_build_cannot_omit_approved_instruction_sources(self):
        self.build()
        instruction_path = self.fixture.state['artifacts']['build-prompt']
        self.record['sources'] = [r for r in self.record['sources'] if r['path'] != instruction_path]
        self.record['subjectDigest'] = rubric.digest(self.record)
        self.save('build')
        self.assertFalse(experience_tests.gate.assess(self.root, 'build')['ready'])

    def test_binding_mutation_cannot_masquerade_as_navigation(self):
        self.case.value['actions'] = [{'id': 'update', 'effect': 'write'}]
        self.build()
        self.record['bindings'][-1]['kind'] = 'native'
        with self.assertRaisesRegex(ValueError, 'Mutation needs'):
            self.assess('build')

    def test_closed_finding_needs_version_and_evidence(self):
        self.defect('D7', 'major')
        item = self.record['findings'][0]
        item.update(status='closed', closedVersion='2')
        with self.assertRaisesRegex(ValueError, 'actual instruction/design'):
            self.assess()

    def test_defects_cannot_omit_severity_register(self):
        self.defect('D7')
        self.record['findings'] = []
        with self.assertRaisesRegex(ValueError, 'severity-tagged'):
            self.assess()

    def test_template_placeholder_cannot_claim_pass_gate(self):
        path = self.root / 'instruction.md'
        path.write_text(path.read_text(encoding='utf-8') + '\n<resolve business decision>\n', encoding='utf-8')
        self.fixture.refresh()
        self.record = app_rubric_stub.attach(self.root, self.fixture.manifest, self.case.value)
        with self.assertRaisesRegex(ValueError, 'template placeholder'):
            self.assess()

    def test_prior_findings_cannot_disappear_or_be_downgraded(self):
        self.defect('D7', 'major')
        old = copy.deepcopy(self.record)
        path = self.root / 'previous-app-review.json'
        path.write_text(json.dumps(old), encoding='utf-8')
        ref = {'path': path.name, 'sha256': rubric.sha(path.read_bytes())}
        self.record['previousReview'] = ref
        self.record['sources'].append(ref)
        self.record['sourceRoles'][ref['path']] = 'previous_review'
        self.record['subjectDigest'] = rubric.digest(self.record)
        self.record['findings'] = []
        # Restore full dimension so the continuity control, not missing open finding, rejects it.
        self.record['dimensions']['D7']['score'] = 2
        for item in self.record['dimensions']['D7']['criteria'].values():
            item['status'] = 'pass'
        with self.assertRaisesRegex(ValueError, 'cannot disappear'):
            self.assess()
        self.record['findings'] = old['findings']
        self.record['findings'][0]['severity'] = 'minor'
        with self.assertRaisesRegex(ValueError, 'downgrade'):
            self.assess()

    def test_independent_reviewer_cannot_be_author(self):
        self.record['reviewer'] = {'id': self.record['authorId'], 'kind': 'independent_ai'}
        with self.assertRaisesRegex(ValueError, 'not independent'):
            self.assess()

    def test_schema_accepts_scaffold_and_review_but_not_extra_fields(self):
        import jsonschema
        schema = json.loads((Path(__file__).resolve().parents[1] / 'schemas/app-rubric-review.schema.json').read_text(encoding='utf-8'))
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.validate(self.record, schema)
        scaffold = rubric.prepare(self.root, 'instruction', self.record['subjects'], self.record['versions'], self.record['sources'], 'synthetic')
        jsonschema.validate(scaffold, schema)
        scaffold['unrequested'] = True
        self.assertFalse(jsonschema.Draft202012Validator(schema).is_valid(scaffold))

    def cli(self, *args):
        with patch('sys.argv', ['app_rubric.py', *args, '--workspace', str(self.root)]), contextlib.redirect_stdout(io.StringIO()):
            return rubric.main()

    def test_cli_check_uses_registered_snapshot_and_prepare_preserves_history(self):
        self.assertEqual(self.cli('check', '--stage', 'instruction', '--record', 'app-instruction-rubric.json'), 0)
        before = (self.root / 'app-instruction-rubric.json').read_bytes()
        self.assertEqual(self.cli('prepare', '--stage', 'instruction', '--record', 'review-next.json', '--author', 'synthetic'), 0)
        next_record = json.loads((self.root / 'review-next.json').read_text(encoding='utf-8'))
        self.assertEqual(next_record['previousReview'], self.fixture.manifest['instructionContract']['appRubric'])
        self.assertIsNone(next_record['reviewer'])
        self.assertEqual(self.cli('prepare', '--stage', 'instruction', '--record', 'app-instruction-rubric.json', '--author', 'synthetic'), 2)
        self.assertEqual(before, (self.root / 'app-instruction-rubric.json').read_bytes())

    def test_cli_check_rejects_inputs_changed_during_assessment(self):
        original = rubric.module
        with patch.object(rubric, 'module', side_effect=lambda name: experience_tests.gate if name == 'readiness' else original(name)), \
                patch.object(experience_tests.gate.Snapshot, 'assert_current', side_effect=ValueError('Synthetic input changed during scan')):
            self.assertEqual(self.cli('check', '--stage', 'instruction', '--record', 'app-instruction-rubric.json'), 2)

    def test_evidence_cannot_escape_workspace(self):
        self.record['sources'][0]['path'] = '../outside.md'
        with self.assertRaisesRegex(ValueError, 'escapes workspace'):
            self.assess()

    def test_closed_findings_preserve_verified_version(self):
        self.defect('D7', 'major')
        row = self.record['findings'][0]
        row.update(status='closed', closedVersion='2', evidence=copy.deepcopy(self.record['gates']['coverage']['evidence']))
        self.record['dimensions']['D7']['score'] = 2
        for criterion in self.record['dimensions']['D7']['criteria'].values():
            criterion['status'] = 'pass'
        result = self.assess()
        self.assertTrue(result['eligible'])
        self.assertEqual(result['closedFindings'], ['F-D7'])

    def test_build_assessment_change_invalidates_only_build_approval(self):
        self.build()
        self.record['gates']['grounding']['finding'] = 'New synthetic build evidence review note'
        self.save('build')
        self.assertEqual(experience_tests.gate.assess(self.root)['marker'], 'INSTRUCTION_COMPLETE')
        self.assertFalse(experience_tests.gate.assess(self.root, 'build')['ready'])

    def test_rubric_rejected_for_claw_without_changing_claw_contract(self):
        self.case.claw()
        self.assertTrue(self.case.review()['ready'])
        self.fixture.manifest['instructionContract']['appRubric'] = {'path': 'app-instruction-rubric.json', 'sha256': '0' * 64}
        self.fixture.save()
        self.assertFalse(self.case.review()['ready'])
