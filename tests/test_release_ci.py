"""Offline gate failure propagation and narrowly selected workflow support."""
import json
import re
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from release import audit, ci


class ReleaseCITests(unittest.TestCase):
    def test_startup_guide_matches_source_and_fits(self):
        guide = (ci.ROOT / 'AGENTS.md').read_bytes()
        self.assertLessEqual(len(guide), 32768)
        start, end = '<!-- BEGIN GENERATED SOUL.md -->', '<!-- END GENERATED SOUL.md -->'
        text = guide.decode('utf8').replace('\r\n', '\n')
        self.assertEqual((text.count(start), text.count(end)), (1, 1))
        self.assertEqual(text.split(start)[1].split(end)[0].strip(),
                         (ci.ROOT / 'SOUL.md').read_text(encoding='utf8').strip())

    def test_entry_guide_distinguishes_assurance_paths(self):
        guide = (ci.ROOT / 'AGENTS.md').read_text(encoding='utf8').split('<!-- END GENERATED SOUL.md -->')[1]
        policy = json.loads((ci.ROOT / 'core/app-rubric.json').read_bytes())
        apps, workflow = guide.split('## Workflow instruction rubric')
        plain, claw = apps.split('**Plain Agentic Apps**')[1].split('**Fusion Claw**')
        maximum = policy['weightedMaximum']
        percent = policy['ratingBands']['passPercent']
        self.assertEqual((percent, maximum), (90, 50))
        self.assertIn(f'{percent}% ({percent * maximum // 100}/{maximum})', plain)
        for term in ('D1–D10', 'hard gate', 'Critical', 'Major', 'instruction and build',
                     'zero dimension', 'mandatory criterion', 'required bindings',
                     'scoring anchors', 'closure ledger', 'numeric budgets'):
            self.assertIn(term, plain)
        for term in ('agentic_application', 'autonomous_outcomes', 'Research', 'Full Auto'):
            self.assertIn(term, claw)
        for term in ('D1–D7', 'fingerprinted', 'criterion judgments', 'INSTRUCTION_COMPLETE',
                     'ATLAS', 'semantic correctness', 'paused, approved or draft'):
            self.assertIn(term, workflow)

    def test_user_reviews_and_internal_state_are_distinct(self):
        guide = (ci.ROOT / 'AGENTS.md').read_text(encoding='utf8')
        self.assertIn('Record INSTRUCTION_READY_FOR_REVIEW internally', guide)
        self.assertIn('Mark work dependent on pending decisions provisional', guide)
        self.assertNotIn('Present INSTRUCTION_READY_FOR_REVIEW', guide)
        for file in ('AGENTS.md', 'docs/build-route.md', 'templates/workflow-build-prompt.md',
                     'integrations/aistudio/README.md'):
            text = (ci.ROOT / file).read_text(encoding='utf8')
            self.assertIn('BUILD_PLAN_READY_FOR_REVIEW internally', text)
            self.assertNotIn('return build_plan_ready_for_review', text.lower())

    def test_entry_points_reach_required_guidance(self):
        # Check reachability independently of wording and prompt structure.
        required = {
            'AGENTS.md',
            'SOUL.md',
            'authoring/agentic-app-rubric.md',
            'authoring/build-plan-assurance.md',
            'authoring/business-rule-confirmation.md',
            'authoring/document-standard.md',
            'authoring/experience-authoring.md',
            'authoring/fscr-configuration-checkpoint.md',
            'authoring/guided-authoring.md',
            'authoring/lifecycle.md',
            'authoring/prompt-efficiency.md',
            'authoring/readiness.md',
            'authoring/scope-control.md',
            'authoring/spec-kit-review.md',
            'authoring/workflow-instruction-rubric.md',
            'core/README.md',
            'docs/architecture.md',
            'docs/build-route.md',
            'docs/configuration-user-manual.md',
            'docs/production-readiness.md',
            'docs/project-brief.md',
            'docs/user-experience.md',
            'evals/README.md',
            'evals/experience-authoring-scenarios.md',
            'evals/intake-scenarios.md',
            'evals/persona-and-scope-scenarios.md',
            'governance/measurement-plan.md',
            'governance/quality-model.md',
            'integrations/README.md',
            'integrations/aistudio/atlas.md',
            'integrations/aistudio/quality.md',
            'integrations/aistudio/run.py',
            'integrations/builder-investigation.md',
            'integrations/configuration.md',
            'integrations/fscr/context.md',
            'integrations/fscr/organization-discovery.md',
            'integrations/native-outcomes.md',
            'integrations/spec-kit/README.md',
            'knowledge/glossary.md',
            'knowledge/workflow-guidelines.md',
            'project/README.md',
            'project/_template/README.md',
            'router/README.md',
            'templates/agentic-app-build-prompt.md',
            'templates/atlas-test-plan.md',
            'templates/fusion-claw-build-prompt.md',
            'templates/hcm-intake.md',
            'templates/specialist-questionnaire.md',
            'templates/workflow-build-prompt.md',
            'templates/workflow-prompt-review.md',
            'templates/workflow-spec-review.md',
        }
        guide = (ci.ROOT / 'AGENTS.md').read_text(encoding='utf8')
        links = set(re.findall(r'\]\(([^)#]+)(?:#[^)]*)?\)', guide))
        self.assertFalse(required - links, sorted(required - links))
        for path in required:
            with self.subTest(path=path):
                self.assertTrue((ci.ROOT / path).read_bytes().strip())

    def test_entry_budget_and_policy_position(self):
        from core import turn_guard
        root = ci.ROOT
        guide = (root / 'AGENTS.md').read_bytes()
        template = (root / 'templates/workspace-AGENTS.md').read_bytes()
        self.assertLessEqual(len(guide), 20 * 1024)
        self.assertLessEqual(len(guide) + len(template) + (root / 'SOUL.md').stat().st_size + 128, 32768)
        self.assertLess(guide.index(b'<!-- BEGIN GENERATED SOUL.md -->'), 2048)
        for entry in (guide, template):
            for phrase in (b'On EVERY message', b'before ANY response', b'Before EACH tool',
                           b'after compaction', b'No lookup', b'permitted HCM part'):
                self.assertIn(phrase, entry[:2048])
        turn_guard.verify_entry(root)

    def test_v120_procedure_coverage(self):
        import hashlib
        guide = (ci.ROOT / 'AGENTS.md').read_text(encoding='utf8')
        self.assertIn('](authoring/execution-contract.md)', guide)
        doc = (ci.ROOT / 'authoring/execution-contract.md').read_text(encoding='utf8')
        baseline = doc[doc.index('Turn functional'):].rstrip().replace('](../', '](')
        # Exact v1.2.0 body from the introductory mission through the last assurance paragraph.
        self.assertEqual(hashlib.sha256(baseline.encode()).hexdigest(),
                         'c038f5de5b9716ee0e0e9c3ef6b4d9ee7d37e41402ae5595b1681468d42001db')

    def test_modified_entry_stops_package_actions(self):
        from core import turn_guard
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'authoring').mkdir()
            for file in ('SOUL.md', 'AGENTS.md', 'authoring/execution-contract.md'):
                shutil.copyfile(ci.ROOT / file, root / file)
            turn_guard.verify_entry(root)
            for file in ('SOUL.md', 'AGENTS.md', 'authoring/execution-contract.md'):
                with self.subTest(file=file):
                    path = root / file
                    original = path.read_bytes()
                    path.write_bytes(original + b' drift')
                    with self.assertRaises(ValueError):
                        turn_guard.verify_entry(root)
                    path.write_bytes(original)

    def test_decision_guidance_and_rehearsals_ship_together(self):
        from evals.scope_sessions import SCENARIOS
        guide = (ci.ROOT / 'AGENTS.md').read_text(encoding='utf8')
        contract = guide.split('<!-- END GENERATED SOUL.md -->', 1)[1]
        for phrase in ('no direct reports, no qualifying leave and incomplete results',
                       'any record visibility changes', 'original start versus first qualifying date',
                       'mixed-duration leave', 'report alone before lookup',
                       'separate owner confirmation of the exact final builder prompt'):
            self.assertIn(phrase, contract)
        review = (ci.ROOT / 'evals/persona-and-scope-scenarios.md').read_text(encoding='utf8')
        for name in ('leave_intake', 'leave_continuation', 'handoff_decisions'):
            self.assertIn(name, review)
            self.assertGreaterEqual(len(SCENARIOS[name]), 2)

    def test_response_trial_checks_tool_starts_and_session_identity(self):
        from evals.scope_sessions import inspect_events
        rows = [{'type': 'thread.started', 'thread_id': 'example'},
                {'type': 'item.started', 'item': {'type': 'web_search'}},
                {'type': 'item.completed', 'item': {'type': 'agent_message', 'text': 'Hello'}},
                {'type': 'turn.completed'}]
        self.assertEqual(inspect_events(rows, 'example')[2], ['web_search'])
        for events, prior in ((rows, 'wrong'), (rows[:-1], 'example'), (rows[1:], None)):
            with self.assertRaises(ValueError):
                inspect_events(events, prior)

    def test_distributed_capabilities_remain_present(self):
        manifest = json.loads((ci.ROOT / 'release/community-files.json').read_bytes())
        inventory = {row['target'] for row in manifest['files']}
        for name in (
            'project/sync-soul.ps1', 'templates/workspace-AGENTS.md',
            'core/scope_policy.py', 'core/business_rules.py', 'core/document_standard.py',
            'core/workflow_documents.py', 'core/workflow_rubric.py', 'core/app_rubric.py',
            'core/experience.py', 'core/readiness.py', 'core/atlas_effects.py',
            'core/builder_controls.py', 'core/native_outcomes.py', 'core/fscr_intake.py',
            'integrations/fscr/run.py', 'integrations/aistudio/run.py',
            'integrations/spec-kit/bootstrap.py', 'integrations/spec-kit/healthcheck.py',
            '.agents/skills/speckit-hcm-authoring-review/SKILL.md',
            '.agents/skills/speckit-hcm-authoring-intake/SKILL.md',
            'tests/test_business_rules.py', 'tests/test_spec_kit_review.py',
            'tests/test_spec_kit_workspace.py', 'tests/test_release_ci.py',
        ):
            with self.subTest(name=name):
                self.assertIn(name, inventory)
                self.assertTrue((ci.ROOT / name).is_file())

    def test_only_exact_startup_helper_is_permitted(self):
        script = 'project/sync-soul.ps1'
        self.assertEqual(audit.allowed(script).as_posix(), script)
        for name in ('project/other.ps1', 'project/_template/other.ps1',
                     'release/public/' + script, 'core/sync-soul.ps1', 'project/other/case.json'):
            with self.subTest(name=name), self.assertRaises(ValueError):
                audit.allowed(name)

    def test_source_substitution_blocks_ci(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            (root / 'release').mkdir()
            manifest = {'files': [{'source': 'release/public/AGENTS.md', 'target': 'AGENTS.md'}]}
            (root / 'release/community-files.json').write_text(json.dumps(manifest), encoding='utf8')
            with patch.object(ci, 'ROOT', root), patch.object(ci.prepare, 'prepare') as prepare:
                with self.assertRaisesRegex(ValueError, 'Distribution source'):
                    ci.run(root / 'project/local-setup/community-release/check', __file__)
                prepare.assert_not_called()

    def test_only_named_ci_workflow_is_admitted(self):
        for name in ('.github/workflows/offline.yml', 'release/public/.github/workflows/offline.yml'):
            self.assertEqual(audit.allowed(name).as_posix(), name)
        for name in ('.github/workflows/send.yml', '.github/workflows/private.json',
                     'release/public/.github/workflows/send.yml'):
            with self.subTest(name=name), self.assertRaises(ValueError):
                audit.allowed(name)

    def test_audit_failure_stops_before_preparation(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'release').mkdir()
            (root / 'release/community-files.json').write_text('{}')
            with patch.object(ci, 'ROOT', root), patch.object(ci.audit, 'audit', return_value={'technicalReady': False}), \
                    patch.object(ci.prepare, 'prepare') as prepare:
                with self.assertRaises(ValueError):
                    ci.run(root / 'project/local-setup/community-release/test', __file__)
                prepare.assert_not_called()

    def test_validation_block_and_exception_are_not_success(self):
        for result in ({'status': 'blocked'}, ValueError('Synthetic integrity failure')):
            with self.subTest(result=type(result).__name__), patch('sys.argv', ['ci', '--output', 'unused']), \
                    patch.object(ci, 'run', side_effect=result if isinstance(result, Exception) else None,
                                 return_value=result):
                self.assertEqual(ci.main(), 2)

    def test_output_outside_private_tree_is_rejected(self):
        with self.assertRaises(ValueError):
            ci.run(ci.ROOT / 'release/forbidden-output', __file__)

    def test_blocked_validation_never_prepares_a_distribution(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            (root / 'release').mkdir()
            (root / 'release/community-files.json').write_text('{}')
            with patch.object(ci, 'ROOT', root), patch.object(ci.audit, 'audit', return_value={'technicalReady': True}), \
                    patch.object(ci.prepare, 'prepare'), patch.object(ci.validate, 'validate', return_value={'status': 'blocked'}), \
                    patch.object(ci.distribution, 'bundle') as bundle:
                self.assertEqual(ci.run(root / 'project/local-setup/community-release/test', __file__)['status'], 'blocked')
                bundle.assert_not_called()


if __name__ == '__main__':
    unittest.main()
