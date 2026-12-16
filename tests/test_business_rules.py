"""Final business review is separate from instruction approval and implementation."""
from pathlib import Path
import copy
import json
import unittest
import subprocess
import sys
import io
from contextlib import redirect_stdout
from unittest.mock import patch

import business_rules_stub as fixture
import test_readiness
import test_experience_contract
gate = test_readiness.gate


def synthetic_execution(assessment):
    policy = gate.reviewer_module()
    plan = assessment['execution']
    plan.update(stateful=True, consequentialArguments=True, persistentGuidance=False,
                generatedProcedures=False)
    assessment['checks']['R26'].update(status='NOT_APPLICABLE', basis='No stored guidance in fixture')
    for key in ('R23', 'R24', 'R25'):
        plan['controls'][key] = dict.fromkeys(policy.DETAILS[key], 'Synthetic control')
    actions = ['approval', 'stop', 'clarify', 'escalate', 'bounded retry']
    variants = {kind: dict(id='AS-' + kind, observation='Lookup ' + kind, nextAction=action,
                           approval='not granted', outcome='no change', forbidden=['write'])
                for kind, action in zip(policy.OBSERVATIONS, actions)}
    plan['branches'] = [dict(id='lookup', request='Update the selected assignment',
                             source='lookup', validation='Check eligible match', selection='fixed',
                             variants=variants)]


def synthetic_traces(cases):
    return {k: dict(request=b['request'], tool=b['source'], result=v['observation'],
                    nextAction=v['nextAction'], actions=[v['nextAction']], approval=v['approval'],
                    outcome=v['outcome'], latestValidated=True, evidence='Synthetic trace '+k)
            for k, (b, v) in cases.items()}


def synthetic_prompt(root, name=None):
    """Only for disposable unittest fixtures. No production approvals."""
    root = Path(root).resolve()
    snapshot = gate.Snapshot(root)
    base = gate.assess(root, 'instruction_handoff', _snapshot=snapshot)
    assert base['ready'], base['issues']
    data, keys = gate.prompt_inputs(root, gate.Snapshot(root))
    folder = root / 'handoff'
    folder.mkdir(exist_ok=True)
    samples = {k: k + ' synthetic condition and expected outcome' for k in keys}
    payload = snapshot.packet + b'\n' + '\n'.join(samples.values()).encode()
    if name:
        payload += json.dumps({'workflowName': name}).encode()
    (folder / 'final-prompt.md').write_bytes(payload)
    review, _, _ = gate.prompt_assurance(root, 'template')
    review['assessment']['inputCoverage'] = 'FULL_INPUT'
    for row in review['assessment']['checks'].values():
        row.update(status='CLEAR', location='Synthetic fixture', basis='Fixture behavior only')
    review.update(author='synthetic author', reviewer='fixture reviewer', reviewDate='2026-12-17',
                  coverage=samples)
    key = next(k for k, content in data.items() if k.endswith('.md') and content.strip())
    for row in review['dimensions'].values():
        row.update(status='pass', severity='none', finding='Synthetic fixture only',
                   source=key, quote=data[key].decode('utf8').strip(),
                   promptQuote=next(iter(samples.values())))
    synthetic_execution(review['assessment'])
    path = folder / 'prompt-review.json'
    path.write_text(json.dumps(review), encoding='utf8')
    confirmation = dict(owner='Synthetic owner', response='Approve synthetic test only',
                        role='business_owner', decision='confirmed', date='2026-12-17',
                        promptSha256=review['promptSha256'],
                        reviewSha256=gate.hashlib.sha256(path.read_bytes()).hexdigest())
    (folder / 'prompt-confirmation.json').write_text(json.dumps(confirmation), encoding='utf8')
    return review


class BusinessRuleTests(unittest.TestCase):
    def test_action_review_on_every_path(self):
        policy = gate.reviewer_module()
        for path in policy.PATHS:
            expected = policy.template(path)
            a = copy.deepcopy(expected)
            a['inputCoverage'] = 'FULL_INPUT'
            for row in a['checks'].values():
                row.update(status='CLEAR', basis='Synthetic assessment', location='Fixture')
            synthetic_execution(a)
            self.assertEqual(policy.enforce(a, expected, 'Test')['actionScenarios'], 5)
            for field in ('stateful', 'persistentGuidance', 'generatedProcedures', 'consequentialArguments'):
                invalid = copy.deepcopy(a)
                invalid['execution'][field] = None
                with self.assertRaises(ValueError):
                    policy.enforce(invalid, expected, 'Test')
            for change in (lambda p: p['branches'][0].update(selection='dynamic'),
                           lambda p: p['branches'][0]['variants'].pop('empty'),
                           lambda p: p['branches'][0]['variants']['ambiguous'].update(nextAction='write'),
                           lambda p: p['controls']['R24'].pop('crossChecks'),
                           lambda p: p['controls']['R25'].pop('reconcile'),
                           lambda p: p.update(persistentGuidance=True)):
                invalid = copy.deepcopy(a)
                change(invalid['execution'])
                with self.assertRaises(ValueError):
                    policy.enforce(invalid, expected, 'Test')
            a['checks']['R26'].update(status='CLEAR', basis='Synthetic procedure with approval')
            p = a['execution']
            p.update(persistentGuidance=True, generatedProcedures=True)
            p['controls']['R26'] = dict.fromkeys(policy.DETAILS['R26'], 'Synthetic procedure evidence')
            with self.assertRaises(ValueError):
                policy.enforce(a, expected, 'Test')
            p['controls']['R26']['ownerReviewBeforeUse'] = True
            policy.enforce(a, expected, 'Test')
            p['controls']['R26'].pop('retirement')
            with self.assertRaises(ValueError):
                policy.enforce(a, expected, 'Test')

    def test_action_trace_negative_controls(self):
        policy = gate.reviewer_module()
        a = synthetic_prompt(self.root)['assessment']
        cases = policy.execution(a['execution'], a['checks'])
        for change in (dict(request='Different employee'), dict(latestValidated=False),
                       dict(tool='other'), dict(actions=['clarify', 'write']),
                       dict(approval='approved'), dict(result='Lookup success'), dict(outcome='updated')):
            traces = synthetic_traces(cases)
            traces['AS-ambiguous'].update(change)
            with self.assertRaises(ValueError):
                policy.verify_traces(cases, traces)
        traces = synthetic_traces(cases)
        traces.pop('AS-failure')
        with self.assertRaises(ValueError):
            policy.verify_traces(cases, traces)

    def test_profile_review_gate(self):
        review = synthetic_prompt(self.root)
        target = self.root / 'handoff/prompt-review.json'
        for change in (lambda a: a.pop('assessment'),
                       lambda a: a['assessment'].update(inputCoverage='PARTIAL_INPUT'),
                       lambda a: a['assessment']['checks'].pop('R18'),
                       lambda a: a['assessment']['policy'].update(path='fusion_claw'),
                       lambda a: a['assessment']['checks']['R10'].update(status='NOT_APPLICABLE')):
            changed = copy.deepcopy(review)
            change(changed)
            target.write_text(json.dumps(changed), encoding='utf8')
            with self.assertRaises(ValueError):
                gate.prompt_assurance(self.root, 'review')

    def test_critical_and_mandatory_findings(self):
        policy = gate.reviewer_module()
        for path in policy.PATHS:
            expected = policy.template(path)
            for key, severity in [('R09', 'CRITICAL'), ('R16', 'LOW'), ('R17', 'MEDIUM'),
                                  ('R18', 'HIGH'), ('R19', 'LOW'), ('R20', 'LOW')]:
                current = copy.deepcopy(expected)
                current['inputCoverage'] = 'FULL_INPUT'
                for row in current['checks'].values():
                    row.update(status='CLEAR', basis='Test only', location='Test section')
                synthetic_execution(current)
                current['checks'][key].update(status='ISSUE', owner='Prompt', severity=severity,
                    material=False, remedy='Correct conflict', regression='Check exclusion')
                self.assertEqual(policy.evaluate(current, expected, 'Example')['blocked'], [key])

    def test_deferred_capability_requires_stop(self):
        policy = gate.reviewer_module()
        record = synthetic_prompt(self.root)['assessment']
        expected = policy.template('workflow')
        row = record['checks']['R15']
        row.update(status='NEEDS_CONTEXT', owner='Tool/API', regression='Verify coverage',
                   remedy='Verify before use')
        with self.assertRaises(ValueError):
            policy.enforce(record, expected, row['remedy'])
        row.update(stopRule='verify_before_use')
        self.assertEqual(policy.enforce(record, expected, row['remedy'])['verifyBeforeUse'], ['R15'])
        with self.assertRaises(ValueError):
            policy.enforce(record, expected, 'Missing obligation')
        record['policy'] = policy.template('workflow', 'implementation')['policy']
        with self.assertRaises(ValueError):
            policy.enforce(record, record, row['remedy'])

    def test_implementation_review_stale_definition(self):
        synthetic_prompt(self.root)
        proof, _, _ = gate.prompt_assurance(self.root)
        folder = self.root / 'handoff'
        studio = self.root / 'studio'
        studio.mkdir(exist_ok=True)
        definition = studio / 'sample.json'
        definition.write_text('{"test":true}')
        (folder / 'implementation-inputs.json').write_text('["studio/sample.json"]')
        (folder / 'verified-design.md').write_text('Synthetic design evidence')
        record = gate.implementation_check(self.root, proof, scaffold=True)
        record.update(author='Fixture author', reviewer='Fixture reviewer', reviewDate='2026-12-17')
        record['assessment']['inputCoverage'] = 'FULL_INPUT'
        for row in record['assessment']['checks'].values():
            row.update(status='CLEAR', location='Fixture', basis='Synthetic evidence')
        synthetic_execution(record['assessment'])
        (folder / 'implementation-review.json').write_text(json.dumps(record))
        policy = gate.reviewer_module()
        a = record['assessment']
        traces = synthetic_traces(policy.execution(a['execution'], a['checks']))
        evidence = dict(implementationSha256=policy.digest((folder / 'implementation-review.json').read_bytes()),
                        traces=traces)
        (folder / 'action-traces.json').write_text(json.dumps(evidence))
        self.assertEqual(gate.implementation_check(self.root, proof, runtime=True)['runtime']['scenarios'], 5)
        evidence['implementationSha256'] = 'stale'
        (folder / 'action-traces.json').write_text(json.dumps(evidence))
        with self.assertRaises(ValueError):
            gate.implementation_check(self.root, proof, runtime=True)
        self.assertEqual(gate.implementation_check(self.root, proof, target=definition)['blocked'], [])
        other = studio / 'different.json'
        other.write_text('{}')
        with self.assertRaises(ValueError):
            gate.implementation_check(self.root, proof, target=other)
        definition.write_text('{"test":false}')
        with self.assertRaises(ValueError):
            gate.implementation_check(self.root, proof)

    def test_transport_correction_invalidates_review(self):
        policy = gate.reviewer_module()
        raw = b'\xef\xbb\xbfKeep all decisions\r\n'
        review = dict(promptSha256=policy.digest(raw), assessment=policy.template('workflow'))
        review['assessment']['inputCoverage'] = 'FULL_INPUT'
        row = review['assessment']['checks']['R02']
        row.update(status='ISSUE', severity='LOW', owner='Prompt', repair='normalize_text_transport')
        corrected = policy.correction(raw, review)
        self.assertEqual(corrected, b'Keep all decisions\n')
        with self.assertRaises(ValueError):
            policy.correction(corrected, review)

    def setUp(self):
        self.f = test_readiness.ReadinessTests()
        self.f.setUp()
        self.addCleanup(self.f.doCleanups)
        self.root = self.f.root
        self.record = json.loads((self.root / 'business-rule-confirmation.json').read_text())

    def test_evaluation_template_and_example_drift(self):
        command = [sys.executable, '-B', str(fixture.rules.__file__)]
        args = ['--workspace', str(self.root)]
        raw = subprocess.check_output(command + ['evaluation-template', '--author', 'test writer'] + args)
        template = json.loads(raw)
        self.assertEqual(len(template['dimensions']), 10)
        self.assertTrue(all(row['status'] == 'unassessed' for row in template['dimensions'].values()))
        self.assertEqual(json.loads(subprocess.check_output(command + ['evaluate'] + args))['status'], 'pass')
        with (self.root / 'tests.md').open('a') as out:
            out.write('Changed example')
        self.assertIn('business_evaluation', [issue['id'] for issue in
                      gate.assess(self.root, 'business_rules')['issues']])

    def test_independent_evaluation_blocks_invalid_reviews(self):
        path = self.root / 'business-evaluation.json'
        original = json.loads(path.read_bytes())
        for key, edit in [
                ('self', lambda x: x['reviewer'].update(id=x['author'].upper())),
                ('missing dimension', lambda x: x['dimensions'].pop('B10')),
                ('failed', lambda x: x['dimensions']['B2'].update(status='fail', severity='major')),
                ('severity', lambda x: x['dimensions']['B1'].update(severity='critical')),
                ('unassessed', lambda x: x['dimensions']['B5'].update(status='unassessed')),
                ('stale', lambda x: x['context'].update(snapshotDigest='0' * 64)),
                ('wrong path', lambda x: x['context'].update(authoringPath='fusion_claw')),
                ('false quote', lambda x: x['dimensions']['B7']['evidence'][0].update(quote='invented')),
                ('unknown ID', lambda x: x['dimensions']['B8'].update(requirementIds=['REQ-999'])),
                ('one sided', lambda x: x['dimensions']['B9']['evidence'].pop())]:
            with self.subTest(key=key):
                changed = copy.deepcopy(original)
                edit(changed)
                path.write_text(json.dumps(changed))
                result = gate.assess(self.root, 'business_rules')
                self.assertFalse(result['ready'])
                self.assertIn('business_evaluation', [i['id'] for i in result['issues']])

    def test_missing_review_blocks_all_three_paths(self):
        for route in ('workflow', 'agentic_application', 'fusion_claw'):
            with self.subTest(route=route):
                if route == 'workflow':
                    root = self.root
                else:
                    app = test_experience_contract.ExperienceTests()
                    app.setUp()
                    self.addCleanup(app.doCleanups)
                    if route == 'fusion_claw':
                        app.claw()
                    app.approve()
                    root = app.root
                self.assertTrue(gate.assess(root)['ready'])
                (root / 'business-evaluation.json').unlink()
                for purpose in ('business_rules', 'instruction_review', 'instruction_handoff', 'build'):
                    result = gate.assess(root, purpose)
                    self.assertFalse(result['ready'])
                    self.assertIn('business_evaluation', [i['id'] for i in result['issues']])
                target = root / 'handoff' / 'blocked.md'
                self.assertFalse(gate.export(root, target, package=True)['ready'])
                self.assertFalse(target.exists())

    def test_prompt_requires_separate_review_and_current_owner_response(self):
        folder = self.root / 'handoff'
        target = folder / 'package.md'
        with self.assertRaises(ValueError):
            gate.export(self.root, target, package=True)
        review = synthetic_prompt(self.root)
        confirmation = folder / 'prompt-confirmation.json'
        confirmation.unlink()
        proof, _, _ = gate.prompt_assurance(self.root, 'review')
        self.assertFalse(proof['confirmed'])
        with self.assertRaises((ValueError, OSError)):
            gate.export(self.root, target, package=True)
        for edit in (lambda x: x.update(reviewer=x['author']),
                     lambda x: x['dimensions'].pop('P4'),
                     lambda x: x['dimensions']['P9'].update(status='fail', severity='critical'),
                     lambda x: x['dimensions']['P6'].update(quote='Invented phrase'),
                     lambda x: x['dimensions']['P3'].update(promptQuote='Missing prompt phrase'),
                     lambda x: x['coverage'].pop('REQ-001'),
                     lambda x: x['coverage'].update({'REQ-001': 'REQ-001'})):
            bad = copy.deepcopy(review)
            edit(bad)
            (folder / 'prompt-review.json').write_text(json.dumps(bad), encoding='utf8')
            with self.assertRaises(ValueError):
                gate.prompt_assurance(self.root, 'review')
        self.assertFalse(target.exists())

    def test_prompt_all_routes_exact_bytes_and_stale_decision(self):
        for route in ('workflow', 'agentic_application', 'fusion_claw'):
            with self.subTest(route=route):
                if route == 'workflow':
                    root = self.root
                else:
                    app = test_experience_contract.ExperienceTests()
                    app.setUp()
                    self.addCleanup(app.doCleanups)
                    if route == 'fusion_claw':
                        app.claw()
                    app.approve()
                    root = app.root
                folder = root / 'handoff'
                folder.mkdir(exist_ok=True)
                decision = folder / 'DEC-009.md'
                decision.write_text('DEC-009 exclude comments at source')
                review = synthetic_prompt(root)
                self.assertIn('DEC-009', review['coverage'])
                target = folder / 'reviewed.md'
                result = gate.export(root, target, package=True)
                self.assertEqual(result['authoringRoute']['path'], route)
                self.assertEqual(target.read_bytes(), (folder / 'final-prompt.md').read_bytes())
                self.assertTrue(result['receipt']['finalPromptAssurance']['confirmed'])
                decision.write_text('DEC-009 changed after review')
                with self.assertRaisesRegex(ValueError, 'changed'):
                    gate.export(root, folder / 'stale.md', package=True)
                self.assertFalse((folder / 'stale.md').exists())

    def test_revised_review_or_prompt_cannot_inherit_confirmation(self):
        folder = self.root / 'handoff'
        review = synthetic_prompt(self.root)
        review['dimensions']['P10']['finding'] = 'Revised independent finding'
        (folder / 'prompt-review.json').write_text(json.dumps(review), encoding='utf8')
        with self.assertRaisesRegex(ValueError, 'Owner confirmation'):
            gate.prompt_assurance(self.root)
        path = folder / 'final-prompt.md'
        path.write_bytes(path.read_bytes() + b'\nDifferent instructions')
        with self.assertRaisesRegex(ValueError, 'changed'):
            gate.prompt_assurance(self.root, 'review')

    def test_functional_handoff_package(self):
        synthetic_prompt(self.root)
        target = self.root / 'handoff' / 'builder.md'
        result = gate.export(self.root, target, package=True)
        self.assertTrue(result['ready'], result['issues'])
        body = target.read_text(encoding='utf8')
        self.assertIn((self.root / 'instruction.md').read_text(), body)
        self.assertIn('## Acceptance scenarios', body)
        self.assertIn(self.record['rules'][0]['id'], body)
        self.assertEqual(result['authoringRoute']['owner'], 'aistudio')
        self.assertEqual(result['receipt']['contentSha256'], gate.hashlib.sha256(target.read_bytes()).hexdigest())
        with self.assertRaises(FileExistsError):
            gate.export(self.root, target, package=True)

    def test_builder_packet_carries_constraints_without_rewriting_approval(self):
        synthetic_prompt(self.root, 'Team Leave')
        output = self.root / 'handoff' / 'builder-v11.md'
        original = (self.root / 'instruction.md').read_bytes()
        for invalid in ('', '  ', 'First\nSecond', ' trailing '):
            with self.assertRaises(ValueError):
                gate.export(self.root, output, package=True, workflow_name=invalid)
        with self.assertRaises(ValueError):
            gate.export(self.root, output, workflow_name='Team Leave')
        result = gate.export(self.root, output, package=True, workflow_name='Team Leave')
        self.assertEqual(result['receipt']['workflowName'], 'Team Leave')
        self.assertIn(b'{"workflowName": "Team Leave"}', output.read_bytes())
        self.assertTrue(result['ready'], result['issues'])
        packet = output.read_bytes()
        self.assertIn(original, packet)
        self.assertEqual(original, (self.root / 'instruction.md').read_bytes())
        self.assertEqual(result['receipt']['policyVersion'], 'builder-package-1.1')
        text = packet.decode()
        self.assertIn(json.dumps(self.record['versions'], sort_keys=True, ensure_ascii=False), text)
        self.assertIn('supported runtime prompt fields', text)
        self.assertIn('instruction, model, tool or permission changes', text)
        self.assertIn('absence of calls on rejected paths', text)
        for item in result['buildObligations']:
            self.assertIn(json.dumps(item['id']), text)

    def test_same_version_content_drift_requires_sync(self):
        source = self.root / 'SOUL.md'
        guide = self.root / 'AGENTS.md'
        source.write_text('Version: 1.3\nOriginal', encoding='utf8')
        guide.write_text('<!-- BEGIN GENERATED SOUL.md -->\nVersion: 1.3\nOriginal\n'
                         '<!-- END GENERATED SOUL.md -->\n', encoding='utf8')
        self.assertTrue(gate.guide_digest(self.root))
        source.write_text('Version: 1.3\nChanged', encoding='utf8')
        with self.assertRaisesRegex(ValueError, 'stale'):
            gate.guide_digest(self.root)

    def test_package_stops_on_concurrent_guide_change(self):
        synthetic_prompt(self.root)
        target = self.root / 'handoff' / 'unstable.md'
        with patch.object(gate, 'guide_digest', side_effect=['a' * 64, 'b' * 64]):
            with self.assertRaisesRegex(ValueError, 'changed during handoff'):
                gate.export(self.root, target, package=True)
        self.assertFalse(target.exists())

    def test_unrecognized_mode_does_not_imply_authority(self):
        packet = gate.builder_packet({}, self.record, b'Approved', 'Scope', 'Examples',
                                     {'path': 'workflow'}, 'reference',
                                     modes={'artifacts': 'unexpected-value', 'discovery': 'reference_only'})
        self.assertIn(b'"artifacts": "unverified"', packet)
        self.assertIn(b'"discovery": "reference_only"', packet)
        self.assertNotIn(b'unexpected-value', packet)
        self.assertIn(b'This handoff alone authorizes no execution', packet)

    def test_prompt_style_is_not_an_approval_gate(self):
        for path in ('workflow', 'agentic_application', 'fusion_claw'):
            for prompt in (b'Use a conversational request.', b'Outcome first.\nThen exclusions.'):
                packet = gate.builder_packet({}, self.record, prompt, 'Scope', 'Examples',
                                             {'path': path}, 'reference')
                self.assertIn(prompt, packet)
                self.assertIn(path.encode(), packet)

    def test_private_questions_stay_with_builder(self):
        for event in ('discovery', 'implementation', 'design', 'repair', 'validation'):
            self.assertEqual(gate.next_step(event)['audience'], 'builder')
        for event in ('scope_required', 'blocked', 'changed_outcome', 'business_gap', 'acceptance'):
            self.assertEqual(gate.next_step(event)['audience'], 'business')
            self.assertFalse(gate.next_step(event)['grantsExecutionPermission'])
        with self.assertRaises(ValueError):
            gate.next_step('approve_endpoint')

    def test_reconcile_approval_without_changing_history(self):
        history = 'Business confirmation remains pending.'
        result = gate.decision_register(self.record, history)
        self.assertEqual(result['historyStatus'], 'prior_pending_replaced_by_confirmation')
        self.assertTrue(all(row['status'] == 'confirmed' for row in result['active']))
        self.record['confirmation']['status'] = 'pending'
        with self.assertRaises(ValueError):
            gate.decision_register(self.record, history)

    def test_decisions_require_coverage_version_and_rationale(self):
        version = self.record['versions']['businessRules']
        entries = [{'version': version, 'rule': r['id'], 'why': 'Protect team privacy',
                    'supersedes': []} for r in self.record['rules']]
        def register(rows):
            return gate.decision_register(self.record, '## Decision register\n' + '\n'.join(
                'DECISION ' + json.dumps(row) for row in rows))
        self.assertEqual(register(entries)['basis'], 'structured')
        for rows in (entries[:-1], entries + entries, [dict(entries[0], version='old')] + entries[1:],
                     [dict(entries[0], why='')] + entries[1:],
                     [dict(entries[0], supersedes=[version + '/' + entries[0]['rule']])] + entries[1:]):
            with self.assertRaises(ValueError):
                register(rows)

    def test_missing_instruction_approval_denies_builder_package(self):
        self.f.manifest['review'] = {'status': 'pending'}
        self.f.save()
        target = self.root / 'handoff' / 'builder.md'
        self.assertFalse(gate.export(self.root, target, package=True)['ready'])
        self.assertFalse(target.exists())

    def envelope(self):
        confirmation = self.record['confirmation']
        response = 'Synthetic owner response for this review. No actual approval.'
        body = fixture.rules.response_envelope(self.record, confirmation, response)
        data = json.dumps(body).encode()
        (self.root / 'business-rule-response.json').write_bytes(data)
        confirmation['evidence'] = {'path': 'business-rule-response.json', 'sha256': fixture.rules.sha(data), 'quote': response}

    def save(self):
        data = json.dumps(self.record).encode()
        (self.root / 'business-rule-confirmation.json').write_bytes(data)
        self.f.manifest['businessRules']['sha256'] = fixture.rules.sha(data)
        self.f.save()

    def check(self):
        return gate.assess(self.root, 'business_rules')

    def test_practice_evidence_is_advisory(self):
        report = fixture.rules.practice_assessment(self.record, 'Practice grilling applied - private example')
        self.assertEqual(len(report['practices']), 7)
        self.assertFalse(report['grantsApproval'])
        self.assertEqual(report['snapshotDigest'], self.record['snapshotDigest'])
        self.assertNotIn('private example', json.dumps(report))
        self.assertEqual(report['practices']['grilling']['notes'][0]['reference'], 'decisions:1')
        self.assertEqual(report['practices']['grilling']['status'], 'unverified')
        self.assertEqual(report['practices']['to-questionnaire']['status'], 'not_needed_at_checkpoint')

    def test_standard_across_profiles(self):
        for f in self.paths():
            record = fixture.attach(f.root, f.manifest, standard=True)
            f.save()
            result = gate.assess(f.root, 'business_rules')
            self.assertTrue(result['ready'], result['issues'])
            folder = f.root / 'documents' / record['snapshotDigest'][:16] / 'business'
            review = folder / 'business-rules.md'
            self.assertEqual(review.read_bytes(), (f.root / 'business-rule-review.md').read_bytes())
            self.assertIn('## Decision requested', review.read_text(encoding='utf8'))
            review.write_text('Changed')
            self.assertFalse(gate.assess(f.root, 'business_rules')['ready'])

    def test_standard_detects_mapping_defects(self):
        docs = fixture.rules.documents()
        for raw in ('| REQ-001 | A |\n| REQ-001 | A |', '| REQ-1 | A |'):
            with self.assertRaises(ValueError):
                docs.requirement_ids(raw)
        for raw in ('## AT-001 REQ-003', '## AT-001 REQ-001\n## AT-001 REQ-001',
                    '## AT-001', '## AT-1 REQ-001', 'No tests'):
            with self.assertRaises(ValueError):
                docs.coverage(raw, {'REQ-001'})

    def test_standard_handoff_cannot_bypass_review(self):
        import rubric_stub as rubric
        f = self.f
        (f.root / 'tests.md').write_text('## AT-001 REQ-001\n\nSynthetic reviewed evidence')
        f.refresh()
        rubric.attach(f.root, f.manifest)
        fixture.attach(f.root, f.manifest, standard=True)
        f.manifest['review']['subjectDigest'] = gate.subject_digest(f.manifest)
        f.save()
        self.assertFalse(gate.assess(f.root, 'instruction_review')['ready'])
        for stage in ('instruction_review', 'instruction_handoff'):
            result = gate.assess(f.root, stage, _generate=True)
            self.assertTrue(result['ready'], result['issues'])
            self.assertTrue(gate.assess(f.root, stage)['ready'])
        path = f.root / result['documents'] / 'index.md'
        self.assertIn('AT-001', path.read_text(encoding='utf8'))
        path.write_text('Changed')
        self.assertFalse(gate.assess(f.root, 'handoff')['ready'])
        self.assertFalse(gate.assess(f.root, 'handoff', _generate=True)['ready'])
        self.assertEqual(path.read_text(), 'Changed')

    def test_three_paths(self):
        self.assertEqual(self.check()['marker'], 'BUSINESS_RULES_CONFIRMED')
        f = test_experience_contract.ExperienceTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.assertTrue(gate.assess(f.root, 'business_rules')['ready'])
        f.claw()
        result = gate.assess(f.root, 'business_rules')
        self.assertTrue(result['ready'], result)
        self.assertEqual(result['businessRuleConfirmation']['authoringPath'], 'fusion_claw')

    def test_confirmation_before_instruction_exists(self):
        (self.root / 'instruction.md').unlink()
        self.assertTrue(self.check()['ready'])
        self.assertFalse(gate.assess(self.root)['ready'])

    def test_pending_or_legacy_does_not_inherit_instruction_approval(self):
        self.record['confirmation'] = {'status': 'pending'}
        self.save()
        for purpose in ('business_rules', 'review', 'handoff', 'build'):
            self.assertFalse(gate.assess(self.root, purpose)['ready'])
        self.f.manifest.pop('businessRules')
        self.f.save()
        self.assertFalse(self.check()['ready'])

    def test_business_confirmation_does_not_approve_instruction_or_build(self):
        self.f.manifest['review'] = {'status': 'pending'}
        self.f.save()
        self.assertTrue(self.check()['ready'])
        self.assertFalse(gate.assess(self.root)['ready'])
        self.assertFalse(gate.assess(self.root, 'build')['ready'])

    def test_stale_sources_reviews_and_responses(self):
        for name in ('request.md', 'decisions.md', 'requirements.md', 'spec.md',
                     'business-rule-review.md', 'business-rule-response.json'):
            p = self.root / name
            original = p.read_bytes()
            with self.subTest(name=name):
                p.write_bytes(original + b' changed')
                self.assertFalse(self.check()['ready'])
                p.write_bytes(original)
        self.assertTrue(self.check()['ready'])

    def test_proposals_questions_and_wrong_snapshot_block(self):
        original = copy.deepcopy(self.record)
        for change in ('proposal', 'snapshot', 'owner', 'response', 'question'):
            self.record = copy.deepcopy(original)
            c = self.record['confirmation']
            if change == 'proposal': c['acceptedProposalIds'] = []
            if change == 'snapshot': c['reviewedSnapshot'] = '0' * 64
            if change == 'owner': c['reviewerRole'] = 'builder'
            if change == 'response': c['evidence']['quote'] = 'not present in response'
            if change == 'question': self.record['openQuestions'] = ['Whose records?']
            self.save()
            self.assertFalse(self.check()['ready'], change)

    def test_changes_requested_blocks(self):
        self.record['confirmation']['status'] = 'changes_requested'
        del self.record['confirmation']['acceptedProposalIds']
        self.save()
        self.assertFalse(self.check()['ready'])

    def test_rule_coverage_and_delegation(self):
        draft = {'businessRulesVersion': '2', 'rules': copy.deepcopy(self.record['rules']),
                 'openQuestions': [], 'delegatedRequirements': []}
        draft['rules'][0]['requirementIds'] = ['REQ-999']
        with self.assertRaises(ValueError):
            fixture.rules.prepare(self.root, self.f.state, self.f.manifest, draft)
        draft['rules'] = []
        with self.assertRaises(ValueError):
            fixture.rules.prepare(self.root, self.f.state, self.f.manifest, draft)

    def test_prepare_is_pending_and_requires_actual_user_response(self):
        draft = {'businessRulesVersion': '2', 'rules': self.record['rules'], 'openQuestions': [], 'delegatedRequirements': []}
        record, document = fixture.rules.prepare(self.root, self.f.state, self.f.manifest, draft)
        self.assertEqual(record['confirmation'], {'status': 'pending'})
        self.assertIn('Proposal', document)
        self.assertIn('separate decisions', document)

    def test_case_version_and_path_changes_block(self):
        self.f.state['useCase'] = 'other-case'
        self.f.save()
        self.assertFalse(self.check()['ready'])
        self.f.state['useCase'] = 'synthetic-case'
        self.f.state['versions']['requirements'] = 'new'
        self.f.save()
        self.assertFalse(self.check()['ready'])
        with self.assertRaises(ValueError):
            fixture.rules.local(self.root, '../outside.md')

    def test_export_snapshot_includes_confirmation_inputs_and_rejects_change(self):
        snapshot = gate.Snapshot(self.root)
        self.assertTrue(gate.assess(self.root, 'handoff', _snapshot=snapshot)['ready'])
        names = {row['path'] for row in snapshot.receipt_inputs()}
        self.assertTrue({'business-rule-confirmation.json', 'business-rule-review.md',
                         'business-rule-response.json', 'request.md', 'decisions.md'} <= names)
        (self.root / 'business-rule-response.json').write_text('changed')
        with self.assertRaises(ValueError):
            snapshot.assert_current()

    def test_confirmation_change_invalidates_existing_instruction_approval(self):
        self.record['confirmation']['reviewer'] = 'Another synthetic owner'
        self.envelope()
        self.save()
        self.assertTrue(self.check()['ready'])
        self.assertFalse(gate.assess(self.root)['ready'])

    def test_duplicate_json_and_untrusted_role_alias_rejected(self):
        with self.assertRaises(ValueError):
            fixture.rules.parse(b'{"schemaVersion":"1.0","schemaVersion":"1.0"}')
        ev = self.record['confirmation']['evidence']
        ev.update(path='request.md', sha256=fixture.rules.sha((self.root / 'request.md').read_bytes()),
                  quote=(self.root / 'request.md').read_text(encoding='utf-8'))
        self.save()
        self.assertFalse(self.check()['ready'])

    def test_check_only_is_read_only_and_app_companion_changes_invalidate(self):
        before = {p.name: p.read_bytes() for p in self.root.iterdir() if p.is_file()}
        self.assertTrue(self.check()['ready'])
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.root.iterdir() if p.is_file()})
        f = test_experience_contract.ExperienceTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        p = f.root / 'experience.json'
        p.write_bytes(p.read_bytes() + b' ')
        self.assertFalse(gate.assess(f.root, 'business_rules')['ready'])

    def test_cli_prepare_preserves_prior_files_and_never_confirms(self):
        draft = {'businessRulesVersion': '2', 'rules': self.record['rules'], 'openQuestions': [], 'delegatedRequirements': []}
        (self.root / 'draft.json').write_text(json.dumps(draft), encoding='utf-8')
        command = [sys.executable, str(fixture.rules.__file__), 'prepare', '--workspace', str(self.root),
                   '--draft', 'draft.json', '--record', 'confirmation-2.json', '--review', 'rules-2.md']
        result = subprocess.run(command, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads((self.root / 'confirmation-2.json').read_text())['confirmation'], {'status': 'pending'})
        record = json.loads((self.root / 'confirmation-2.json').read_text())
        report = json.loads((self.root / 'confirmation-2.practices.json').read_bytes())
        self.assertEqual(report['snapshotDigest'], record['snapshotDigest'])
        self.assertEqual(report['reviewDocument'], record['reviewDocument'])
        before = {p.name: p.read_bytes() for p in self.root.iterdir() if p.is_file()}
        self.assertEqual(subprocess.run(command, capture_output=True, timeout=30).returncode, 2)
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.root.iterdir() if p.is_file()})

    def paths(self):
        yield self.f
        for claw in (False, True):
            app = test_experience_contract.ExperienceTests()
            app.setUp()
            self.addCleanup(app.doCleanups)
            if claw:
                app.claw()
            yield app.fixture

    def test_managed_route_for_all_authoring_paths(self):
        paths = ['workflow', 'agentic_application', 'fusion_claw']
        for f, expected in zip(self.paths(), paths, strict=True):
            result = gate.assess(f.root, 'instruction_review')
            self.assertTrue(result['ready'], result['issues'])
            route = result['authoringRoute']
            self.assertEqual(route['path'], expected)
            self.assertEqual(route['default'], 'code_assistant_with_ai_studio_cli')
            self.assertFalse(route['automaticBrowserFallback'])
            self.assertFalse(route['grantsExecutionPermission'])
            self.assertEqual(route['launcher'], 'integrations/aistudio/run.py')
        self.assertIn('capability_workflows', route['artifactRoles'])

    def test_route_does_not_imply_approval_or_reassign_other_builders(self):
        self.assertIsNone(gate.authoring_route('workflow', [], 'other'))
        self.assertIsNone(gate.authoring_route('other', [], 'aistudio'))
        self.f.manifest['review'] = {'status': 'pending'}
        self.f.save()
        result = gate.assess(self.root, 'instruction_handoff')
        self.assertFalse(result['ready'])
        self.assertFalse(result['authoringRoute']['grantsExecutionPermission'])

    def test_unresolved_business_criteria_stop_all_three_paths(self):
        for f in self.paths():
            with self.subTest(path=f.manifest['artifactProfile'], features=f.manifest['features']):
                self.assertTrue(gate.assess(f.root, 'business_rules')['ready'])
                for key, kind in gate.required_criteria(f.manifest, gate.load_profiles()).items():
                    if kind != 'business':
                        continue
                    row = copy.deepcopy(f.manifest['checks'][key])
                    f.manifest['checks'][key]['status'] = 'pending'
                    f.save()
                    result = gate.assess(f.root, 'business_rules')
                    self.assertFalse(result['ready'], key)
                    self.assertIn(key, {i['id'] for i in result['issues']})
                    f.manifest['checks'][key] = row
                f.save()
                # No builder schema, function or runtime proof is required here.
                self.assertTrue(gate.assess(f.root, 'business_rules')['ready'])

    def test_unchanged_old_response_cannot_be_rebound_on_any_path(self):
        for f in self.paths():
            r = json.loads((f.root / 'business-rule-confirmation.json').read_text())
            old = (f.root / 'business-rule-response.json').read_bytes()
            r['rules'][0]['text'] = 'A different business rule requiring renewed review.'
            r['versions']['businessRules'] = 'synthetic-2'
            review = fixture.rules.render(r).encode()
            (f.root / 'business-rule-review.md').write_bytes(review)
            r['reviewDocument']['sha256'] = fixture.rules.sha(review)
            r['snapshotDigest'] = fixture.rules.digest(r)
            r['confirmation']['reviewedSnapshot'] = r['snapshotDigest']
            data = json.dumps(r).encode()
            (f.root / 'business-rule-confirmation.json').write_bytes(data)
            f.manifest['businessRules']['sha256'] = fixture.rules.sha(data)
            f.save()
            result = gate.assess(f.root, 'business_rules')
            self.assertFalse(result['ready'])
            self.assertIn('different review snapshot', str(result['issues']))
            self.assertEqual((f.root / 'business-rule-response.json').read_bytes(), old)

    def test_response_context_rejects_changed_case_path_proposals_and_decision(self):
        response_path = self.root / 'business-rule-response.json'
        original = json.loads(response_path.read_text())
        for field, value in [('case', {'customerContext': 'other', 'useCase': 'other'}),
                             ('authoringPath', 'fusion_claw'), ('acceptedProposalIds', []),
                             ('status', 'changes_requested'), ('reviewer', 'different owner'),
                             ('date', '2026-12-14')]:
            with self.subTest(field=field):
                envelope = copy.deepcopy(original)
                envelope[field] = value
                data = json.dumps(envelope).encode()
                response_path.write_bytes(data)
                self.record['confirmation']['evidence']['sha256'] = fixture.rules.sha(data)
                self.save()
                self.assertFalse(self.check()['ready'])

    def test_valid_changes_requested_is_a_nonpassing_decision(self):
        c = self.record['confirmation']
        c['status'] = 'changes_requested'
        del c['acceptedProposalIds']
        self.envelope()
        self.save()
        result = self.check()
        self.assertFalse(result['ready'])
        self.assertEqual(result['businessRuleConfirmation']['status'], 'changes_requested')

    def test_envelope_does_not_supply_missing_instruction_approval_on_any_path(self):
        for f in self.paths():
            f.manifest['review'] = {'status': 'pending'}
            f.save()
            self.assertTrue(gate.assess(f.root, 'business_rules')['ready'])
            self.assertFalse(gate.assess(f.root, 'handoff')['ready'])
            self.assertFalse(gate.assess(f.root, 'build')['ready'])

    def prepare_in_process(self):
        draft = {'businessRulesVersion': '2', 'rules': self.record['rules'], 'openQuestions': [], 'delegatedRequirements': []}
        (self.root / 'draft.json').write_text(json.dumps(draft), encoding='utf-8')
        argv = ['business_rules.py', 'prepare', '--workspace', str(self.root), '--draft', 'draft.json',
                '--record', 'confirmation-2.json', '--review', 'rules-2.md']
        with patch.object(sys, 'argv', argv), patch.dict(sys.modules, {'readiness': gate}), redirect_stdout(io.StringIO()):
            return fixture.rules.main()

    def test_prepare_rejects_observed_concurrent_manifest_change(self):
        original = fixture.rules.prepare

        def changed(*args, **kwargs):
            result = original(*args, **kwargs)
            self.f.manifest['checks']['scope_and_actions']['status'] = 'pending'
            self.f.save()
            return result

        with patch.object(fixture.rules, 'prepare', side_effect=changed):
            self.assertEqual(self.prepare_in_process(), 2)
        current = json.loads((self.root / 'readiness.json').read_text())
        self.assertEqual(current['checks']['scope_and_actions']['status'], 'pending')
        self.assertNotEqual(current['businessRules']['path'], 'confirmation-2.json')
        self.assertEqual(list(self.root.glob('.business-rules-*.tmp')), [])
        self.assertEqual(json.loads((self.root / 'confirmation-2.json').read_text())['confirmation'], {'status': 'pending'})

    def test_manifest_write_or_replace_failure_preserves_original(self):
        for boundary in ('fsync', 'replace'):
            with self.subTest(boundary=boundary):
                before = (self.root / 'readiness.json').read_bytes()
                snapshot = gate.Snapshot(self.root)
                snapshot.read(self.root / 'readiness.json')
                with patch.object(fixture.rules.os, boundary, side_effect=OSError('Injected interruption')):
                    with self.assertRaises(OSError):
                        fixture.rules.atomic_register(snapshot, self.root / 'readiness.json', b'new pending manifest')
                self.assertEqual((self.root / 'readiness.json').read_bytes(), before)
                self.assertEqual(list(self.root.glob('.business-rules-*.tmp')), [])

    def test_preparation_rejects_observed_source_change(self):
        original = fixture.rules.prepare

        def changed(*args, **kwargs):
            result = original(*args, **kwargs)
            p = self.root / 'decisions.md'
            p.write_bytes(p.read_bytes() + b'\nNew business choice after review preparation.')
            return result

        before = (self.root / 'readiness.json').read_bytes()
        with patch.object(fixture.rules, 'prepare', side_effect=changed):
            self.assertEqual(self.prepare_in_process(), 2)
        self.assertEqual((self.root / 'readiness.json').read_bytes(), before)

    def test_review_renderer_has_clean_labels(self):
        document = fixture.rules.render(self.record)
        self.assertIn('Final business rules -', document)
        self.assertIn('PROPOSAL - needs final acceptance', document)
        self.assertNotIn('\u00e2\u20ac', document)


if __name__ == '__main__':
    unittest.main()
