"""Read-only structural regressions; these do not grade assertion meaning."""
import copy
import hashlib
import json
import unittest
from core import workflow_documents as documents
import test_readiness as base
import rubric_stub

REQ = '| ID | Rule | Acceptance |\n| --- | --- | --- |\n| REQ-001 | Show results | AT-001 |'
INSTRUCTION = '| Control | Rule |\n| --- | --- |\n| CTRL-01 | No unauthorized reads |\n\nApply CTRL-01.\n\n| Test | Requirements | Expected |\n| --- | --- | --- |\n| AT-001 | REQ-001 | Show results |'
ACCEPTANCE = '## AT-001 — REQ-001\n\nPhase: runtime. Evidence owner: aistudio. Backend: oracle-atlas.\n\nExpected results.\n\nRequired evidence: Synthetic native output'
CASES = [{'id': 'AT-001', 'phase': 'runtime', 'backend': 'oracle-atlas', 'evidenceOwner': 'aistudio', 'requiredEvidence': ['Synthetic native output']}]


class WorkflowDocumentTests(unittest.TestCase):
    def test_area_is_frozen_when_indexing(self):
        source = '| ID | Area | Rule |\n|---|---|---|\n| REQ-001 | Dates | Show results |'
        indexed = '| ID | Area | Rule | Acceptance tests |\n|---|---|---|---|\n| REQ-001 | Dates | Show results | AT-001 |'
        self.check(req=documents.indexed_requirements(source, indexed))
        for old, new in [('Dates', 'Other'), ('Show', 'Hide'), ('AT-001', 'unknown')]:
            with self.subTest(old=old), self.assertRaises(ValueError):
                documents.indexed_requirements(source, indexed.replace(old, new))
        with self.assertRaises(ValueError):
            documents.indexed_requirements(source + '\n| ID | Rule |', indexed + '\n| ID | Rule |')

    def check(self, req=REQ, instruction=INSTRUCTION, acceptance=ACCEPTANCE, cases=None):
        return documents.assess(req, instruction, acceptance, copy.deepcopy(CASES) if cases is None else cases)

    def test_frozen_rules_with_separate_index(self):
        source = '| ID | Rule |\n|---|---|\n| REQ-001 | Show results |'
        index = '| ID | Rule | Acceptance tests |\n|---|---|---|\n| REQ-001 | Show results | AT-001 |'
        self.check(documents.indexed_requirements(source, index))
        for changed in (index.replace('Show', 'Hide'), index + '\nextra', index.replace('AT-001', 'AT-002')):
            with self.assertRaises(ValueError):
                self.check(documents.indexed_requirements(source, changed))

    def test_valid_explicit_mappings_and_controls(self):
        result = self.check()
        self.assertEqual(result['phaseCounts'], {'authoring': 0, 'builder': 0, 'runtime': 1})
        self.assertEqual(result['sharedControls'], 1)

    def test_multiple_requirement_mapping_is_valid(self):
        req = REQ + '\n| REQ-002 | Safe partial results | AT-001 |'
        self.check(req, INSTRUCTION.replace('| REQ-001 | Show', '| REQ-001, REQ-002 | Show'), ACCEPTANCE.replace('REQ-001', 'REQ-001, REQ-002'))

    def test_lettered_subcases_are_independent_cases_not_parent_aliases(self):
        ids=['AT-025a','AT-025b','AT-025c']
        req=REQ.replace('AT-001',', '.join(ids))
        instruction=INSTRUCTION.replace('AT-001',ids[0])+'\n'+'\n'.join(f'| {tid} | REQ-001 | Show results |' for tid in ids[1:])
        acceptance='\n\n'.join(ACCEPTANCE.replace('AT-001',tid) for tid in ids)
        cases=[{**CASES[0],'id':tid} for tid in ids]
        result=self.check(req,instruction,acceptance,cases)
        self.assertEqual(result['scenarios'],3)
        with self.assertRaisesRegex(ValueError,'reverse mapping'):
            self.check(req.replace(', '.join(ids),'AT-025'),instruction,acceptance,cases)

    def test_lettered_subcase_heading_or_plan_cannot_collapse_to_parent(self):
        req=REQ.replace('AT-001','AT-025a');instruction=INSTRUCTION.replace('AT-001','AT-025a')
        acceptance=ACCEPTANCE.replace('AT-001','AT-025a');cases=[{**CASES[0],'id':'AT-025a'}]
        with self.assertRaisesRegex(ValueError,'headings differ'):
            self.check(req,instruction,acceptance.replace('AT-025a','AT-025'),cases)
        with self.assertRaisesRegex(ValueError,'case-plan IDs differ'):
            self.check(req,instruction,acceptance,[{**cases[0],'id':'AT-025'}])

    def test_reverse_mapping_drift_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'reverse mapping'):
            self.check(REQ.replace('AT-001', 'AT-002'))

    def test_orphan_markdown_acceptance_row_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'detached Markdown row AT-001'):
            self.check(instruction=INSTRUCTION.replace('| AT-001 |', '\n| AT-001 |'))

    def test_missing_control_and_duplicate_control_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'undefined shared control'):
            self.check(instruction=INSTRUCTION.replace('| CTRL-01 | No unauthorized reads |\n', ''))
        with self.assertRaisesRegex(ValueError, 'duplicate row CTRL-01'):
            self.check(instruction=INSTRUCTION.replace('| CTRL-01 | No unauthorized reads |', '| CTRL-01 | No unauthorized reads |\n| CTRL-01 | Another rule |'))

    def test_unknown_requirement_and_heading_drift_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'REQ mapping'):
            self.check(instruction=INSTRUCTION.replace('| REQ-001 | Show', '| REQ-002 | Show'))
        with self.assertRaisesRegex(ValueError, 'headings differ'):
            self.check(acceptance=ACCEPTANCE.replace('REQ-001', 'REQ-002'))

    def test_phase_backend_owner_and_evidence_are_required(self):
        for update, expected in [({'phase': 'authoring'}, 'phase/backend'), ({'evidenceOwner': ''}, 'owner missing'), ({'requiredEvidence': []}, 'evidence missing')]:
            with self.subTest(update=update), self.assertRaisesRegex(ValueError, expected):
                cases=copy.deepcopy(CASES);cases[0].update(update);self.check(cases=cases)

    def test_phase_denominators_are_separate_and_no_execution_is_inferred(self):
        for phase, backend in documents.PHASES.items():
            cases=copy.deepcopy(CASES);cases[0].update(phase=phase,backend=backend)
            acceptance=ACCEPTANCE.replace('Phase: runtime.',f'Phase: {phase}.').replace('Backend: oracle-atlas.',f'Backend: {backend}.')
            result=self.check(cases=cases,acceptance=acceptance)
            self.assertEqual(result['phaseCounts'][phase], 1)
            self.assertNotIn('passedTests', result)

    def test_acceptance_phase_owner_backend_and_evidence_must_match_plan(self):
        for old,new in [('Phase: runtime.', 'Phase: authoring.'),('Evidence owner: aistudio.', 'Evidence owner: coordinator.'),('Backend: oracle-atlas.', 'Backend: authoring-review.'),('Required evidence: Synthetic native output', 'Required evidence: Different proof')]:
            with self.subTest(old=old), self.assertRaisesRegex(ValueError, 'acceptance .* differs'):
                self.check(acceptance=ACCEPTANCE.replace(old,new))

    def test_missing_case_plan_entry_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'case-plan IDs differ'):
            self.check(cases=[])


class WorkflowDocumentGateTests(unittest.TestCase):
    def setUp(self):
        fixture=base.ReadinessTests();fixture.setUp();self.addCleanup(fixture.doCleanups)
        self.fixture=fixture;self.root=fixture.root
        ids=[f'AT-{n:03}' for n in range(1,5)]
        (self.root/'requirements.md').write_text(REQ.replace('AT-001', ', '.join(ids)), encoding='utf-8')
        instruction=INSTRUCTION+'\n'+'\n'.join(f'| {tid} | REQ-001 | Synthetic expected result |' for tid in ids[1:])
        (self.root/'instruction.md').write_text(instruction, encoding='utf-8')
        (self.root/'tests.md').write_text('\n\n'.join(f'## {tid} — REQ-001\n\nPhase: runtime. Evidence owner: synthetic builder. Backend: oracle-atlas.\n\nSynthetic assertion.\n\nRequired evidence: Synthetic report' for tid in ids), encoding='utf-8')
        plan=json.loads((self.root/'cases.json').read_text())
        for tid,case in zip(ids,plan['cases']):
            case.update(id=tid,phase='runtime',backend='oracle-atlas',evidenceOwner='synthetic builder',requiredEvidence=['Synthetic report'])
        (self.root/'cases.json').write_text(json.dumps(plan),encoding='utf-8')
        fixture.manifest['instructionContract']['documentChecks']={'policyVersion':documents.POLICY}
        self.refresh_for_synthetic_review()

    def refresh_for_synthetic_review(self):
        self.fixture.manifest['instructionContract']['casePlan']['sha256']=hashlib.sha256((self.root/'cases.json').read_bytes()).hexdigest()
        self.fixture.refresh();rubric_stub.attach(self.root,self.fixture.manifest);self.fixture.save()

    def snapshot(self):
        return {str(p.relative_to(self.root)):p.read_bytes() for p in self.root.rglob('*') if p.is_file()}

    def test_gate_runs_structural_checks_and_never_writes(self):
        before=self.snapshot();result=base.gate.assess(self.root,'instruction_review')
        self.assertTrue(result['ready'],result)
        self.assertEqual(result['instructionQuality']['documentChecks']['status'],'pass')
        self.assertEqual(before,self.snapshot())

    def test_refreshed_evidence_does_not_hide_reverse_mapping_defect(self):
        p=self.root/'requirements.md';p.write_text(p.read_text().replace(', AT-004',''),encoding='utf-8')
        self.refresh_for_synthetic_review();before=self.snapshot();result=base.gate.assess(self.root,'instruction_review')
        self.assertFalse(result['ready']);self.assertIn('reverse mapping',str(result['issues']))
        self.assertEqual(before,self.snapshot())

    def test_stale_assessed_bytes_are_rejected_without_repair(self):
        p=self.root/'instruction.md';p.write_text(p.read_text()+'\nChanged after review',encoding='utf-8')
        before=self.snapshot();result=base.gate.assess(self.root,'instruction_review')
        self.assertFalse(result['ready']);self.assertIn('Stale instruction subject',str(result['issues']))
        self.assertEqual(before,self.snapshot())

    def test_document_policy_is_bound_to_approval_digest(self):
        with_checks=base.gate.subject_digest(self.fixture.manifest)
        del self.fixture.manifest['instructionContract']['documentChecks']
        self.assertNotEqual(with_checks,base.gate.subject_digest(self.fixture.manifest))


if __name__=='__main__':
    unittest.main()
