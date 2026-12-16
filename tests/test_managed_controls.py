"""Synthetic end-to-end gate composition; all native processes are mocked."""
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

from core import builder_controls as controls
from core.builder_investigation import assess
from native_stub import NativeProcess


ROOT = Path(__file__).resolve().parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


fixtures = load("_readiness_fixtures", ROOT / "tests/test_readiness.py")
launcher = load("_managed_launcher", ROOT / "integrations/aistudio/run.py")
fscr = load("_fscr_adapter", ROOT / "integrations/fscr/discover_business_units.py")


class ManagedControlTests(unittest.TestCase):
    def setUp(self):
        self.fixture = fixtures.ReadinessTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.case = self.fixture.root
        self.studio = self.case / "studio"
        self.studio.mkdir()
        self.fixture.state["modes"] = {"artifacts": "local_build", "discovery": "authorized_read_only"}
        self.fixture.state["stage"] = "build_handoff"
        self.fixture.save()
        self.control = {"policyVersion": "builder-controls-1.0", "investigations": []}
        self.save_control()
        from test_business_rules import synthetic_prompt
        synthetic_prompt(self.case)

    def test_unconfirmed_or_altered_prompt_blocks_changes(self):
        path = self.case / 'handoff/final-prompt.md'
        path.write_bytes(path.read_bytes() + b'Changed after confirmation')
        self.assertEqual(self.check()['errorCode'], 'FINAL_PROMPT_REQUIRED')

    def save_control(self):
        (self.case / "builder-control.json").write_text(json.dumps(self.control), encoding="utf-8")

    def register(self, outcome="fail", kind="repair", effect="none"):
        ledger = {"builderRoute": "aistudio", "artifactProfile": "workflow", "boundaryId": "synthetic.contract",
                  "attempts": [{"id": "one", "kind": kind, "outcome": outcome,
                                "sideEffectState": effect, "evidenceRefs": ["business.md"]}]}
        path = self.case / "ledger.json"
        path.write_text(json.dumps(ledger), encoding="utf-8")
        self.control["investigations"] = [{"path": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}]
        self.save_control()
        return ledger

    def check(self, command=None):
        return controls.check(command or ["do-modify-node"], self.studio)

    def test_approved_instruction_allows_local_builder_preflight(self):
        result = self.check()
        self.assertTrue(result["ok"])
        self.assertFalse(result["grantsExecutionPermission"])

    def test_named_bo_metadata_search_is_allowed_in_prompt_only_mode(self):
        self.fixture.state['modes']['artifacts']='prompt_only';self.fixture.save()
        self.assertTrue(self.check(['search-business-objects','--user-input','Synthetic metadata only'])['ok'])
        self.assertFalse(self.check(['do-create-workflow'])['ok'])
        self.assertFalse(self.check(['search-unknown-mutating-command'])['ok'])

    def test_bo_metadata_search_keeps_scope_and_operation_failure_stops(self):
        journal=Mock();journal.check_journal.return_value={'ok':False,'errorCode':'SYNTHETIC_METADATA_STOP'}
        real_load=controls.load_module
        with patch.object(controls,'load_module',side_effect=lambda name:journal if name=='native_outcomes' else real_load(name)):
            result=self.check(['search-business-objects'])
        self.assertFalse(result['ok']);self.assertEqual(result['errorCode'],'SYNTHETIC_METADATA_STOP')
        journal.check_journal.assert_called_once_with(self.studio,lock_held=False,operation_filter='search-business-objects')
        self.fixture.manifest['scope']['domain']='procurement';self.fixture.save()
        self.assertEqual(self.check(['search-business-objects'])['errorCode'],'SCOPE_POLICY_BLOCKED')

    def test_atlas_runtime_preparation_stops_before_native_or_settings(self):
        commands = [
            ["do-record-workflow-test"], ["do-record-app-test-data"],
            ["do-apply-workflow-test-data"], ["do-apply-app-test-data"],
            ["do-sync-app-tests"], ["do-mask-test-data"],
            ["do-update-workflow-test"], ["do-update-app-test"],
        ]
        for op in ("do-generate-workflow-test", "do-generate-app-test"):
            for flags in ([], ["--data-capture-policy", "record-now"],
                          ["--data-capture-policy=record-now"],
                          ["--data-capture-policy", "record-later", "--data-capture-policy=record-now"]):
                commands.append([op, *flags])
        for command in commands:
            with self.subTest(command=command):
                rc, prepare, native, output = self.invoke_launcher(command)
                self.assertNotEqual(rc, 0)
                prepare.assert_not_called()
                native.assert_not_called()
                self.assertIn("Connected execution is deferred", output)

    def test_atlas_local_scaffold_and_help_stay_available(self):
        for op in ("do-generate-workflow-test", "do-generate-app-test"):
            self.assertTrue(self.check([op, "--data-capture-policy", "record-later"])["ok"])
            self.assertTrue(self.check([op, "--data-capture-policy=record-later"])["ok"])
        self.assertTrue(self.check(["do-mask-test-data", "--dry-run", "true"])["ok"])
        self.assertTrue(self.check(["do-record-workflow-test", "--help"])["ok"])

    def test_atlas_connected_mode_does_not_grant_execution_permission(self):
        self.fixture.state["modes"]["artifacts"] = "connected_build_test"
        self.fixture.save()
        self.assertFalse(self.check(["do-sync-app-tests"])["ok"])
        gate = controls.load_module("readiness")
        proof, _, _ = gate.prompt_assurance(self.case)
        folder = self.case / "handoff"
        (self.studio / "app.json").write_text('{"synthetic":true}')
        (folder / "implementation-inputs.json").write_text('["studio/app.json"]')
        (folder / "verified-design.md").write_text("Synthetic test only")
        record = gate.implementation_check(self.case, proof, scaffold=True)
        record.update(author="Fixture author", reviewer="Fixture reviewer", reviewDate="2026-12-17")
        record["assessment"]["inputCoverage"] = "FULL_INPUT"
        for row in record["assessment"]["checks"].values():
            row.update(status="CLEAR", location="Fixture", basis="Synthetic evidence")
        from test_business_rules import synthetic_execution
        synthetic_execution(record["assessment"])
        (folder / "implementation-review.json").write_text(json.dumps(record))
        result = self.check(["do-sync-app-tests"])
        self.assertTrue(result["ok"])
        self.assertFalse(result["grantsExecutionPermission"])

    def test_changed_instruction_blocks_despite_existing_approval(self):
        (self.case / "instruction.md").write_text("changed", encoding="utf-8")
        self.assertEqual(self.check()["errorCode"], "INSTRUCTION_HANDOFF_REQUIRED")

    def test_missing_index_fails_closed(self):
        (self.case / "builder-control.json").unlink()
        self.assertFalse(self.check()["ok"])

    def test_blocked_ledger_stops_changes(self):
        self.register()
        self.assertEqual(self.check()["errorCode"], "BUILDER_INVESTIGATION_STOP")

    def test_side_effects_stop_even_after_observed_pass(self):
        self.register(outcome="pass", effect="possible")
        result = self.check()
        self.assertEqual(result["assessment"]["status"], "reconcile")

    def test_registered_scoped_pass_allows_preflight(self):
        self.register(outcome="pass", kind="initial")
        self.assertTrue(self.check()["ok"])

    def test_missing_evidence_and_changed_ledger_block(self):
        self.register(outcome="pass", kind="initial")
        path = self.case / "ledger.json"
        path.write_text(path.read_text() + " ", encoding="utf-8")
        self.assertFalse(self.check()["ok"])
        self.register(outcome="pass", kind="initial")
        (self.case / "business.md").unlink()
        self.assertFalse(self.check()["ok"])

    def test_escape_absolute_and_duplicate_json_rejected(self):
        for path in ("../outside.json", "C:/outside.json", "/outside.json"):
            self.control["investigations"] = [{"path": path, "sha256": "x"}]
            self.save_control()
            self.assertFalse(self.check()["ok"])
        (self.case / "builder-control.json").write_text('{"policyVersion":"x","policyVersion":"builder-controls-1.0","investigations":[]}', encoding="utf-8")
        self.assertFalse(self.check()["ok"])

    def test_duplicate_boundary_cannot_be_registered_twice(self):
        self.register(kind="initial")
        self.control["investigations"] *= 2
        self.save_control()
        self.assertFalse(self.check()["ok"])

    def test_mode_restricts_prompt_only_and_connected_operations(self):
        self.assertFalse(self.check(["run-workflow-test"])["ok"])
        self.assertFalse(self.check(["do-save-workflow"])["ok"])
        self.fixture.state["modes"]["artifacts"] = "prompt_only"
        self.fixture.save()
        self.assertFalse(self.check()["ok"])

    def test_unknown_profile_route_cannot_invoke_builder(self):
        self.fixture.manifest["builderRoute"] = "domain_builder"
        self.fixture.save()
        self.assertFalse(self.check()["ok"])

    def test_inspection_validation_and_help_remain_available_when_blocked(self):
        self.register()
        for command in (["get-debugger-results-for-nodes"], ["validate-workflow"], ["run-workflow-test", "--help"]):
            self.assertTrue(self.check(command)["ok"])

    def test_authentication_recovery_does_not_require_instruction_approval(self):
        (self.case / "builder-control.json").unlink()
        (self.case / "readiness.json").unlink()
        self.assertTrue(self.check(["authenticate"])["ok"])
        self.assertTrue(self.check(["whoami"])["ok"])

    def invoke_launcher(self, command, process=None):
        pkg = self.case / "upstream"
        script = pkg / ".agents/skills/aistudio/scripts/aistudio.js"
        script.parent.mkdir(parents=True, exist_ok=True)
        script.write_text("// synthetic; never executed", encoding="utf-8")
        registry = self.case / "registry.json"
        registry.write_text(json.dumps({"packages": {"fscr": {"root": str(self.case / "fscr")},
            "aistudio": {"root": str(pkg), "workspace": str(self.studio), "properties": "unused"}},
            "runtimes": {"node": "never-executed"}}), encoding="utf-8")
        with patch.object(launcher, "prepare_workspace") as prepare, patch.object(launcher.subprocess, "Popen", return_value=process or NativeProcess()) as native, contextlib.redirect_stdout(io.StringIO()) as output, contextlib.redirect_stderr(io.StringIO()):
            rc = launcher.main(["--registry", str(registry), "--", *command])
        return rc, prepare, native, output.getvalue()

    def test_launcher_block_occurs_before_settings_or_native_process(self):
        self.register()
        self.fixture.state["modes"]["artifacts"] = "connected_build_test"
        self.fixture.save()
        rc, prepare, native, output = self.invoke_launcher(["run-workflow-test", "--test", "synthetic"])
        self.assertEqual(rc, 2)
        self.assertEqual(json.loads(output)["errorCode"], "BUILDER_INVESTIGATION_STOP")
        prepare.assert_not_called()
        native.assert_not_called()

    def test_launcher_real_readiness_then_mocked_native_call(self):
        rc, prepare, native, _ = self.invoke_launcher(["do-modify-node", "--node-code", "SYNTHETIC"])
        self.assertEqual(rc, 0)
        prepare.assert_called_once()
        native.assert_called_once()

    def test_fscr_forbidden_after_handoff_even_if_stage_relabelled(self):
        for stage in ("build_handoff", "clarification"):
            self.fixture.state["stage"] = stage
            self.fixture.save()
            with self.assertRaises(ValueError):
                controls.check_fscr_stage(self.case)

    def test_fscr_cli_stops_before_transport_or_registry(self):
        argv = ["adapter", "--workspace", str(self.case), "--output", "evidence/test", "--ldg-name", "Synthetic LDG", "--effective-date", "2026-11-21"]
        with patch("sys.argv", argv), patch.object(fscr, "FscrGet") as transport, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(fscr.main(), 2)
        transport.assert_not_called()

    def test_repeated_diagnostic_cycle_is_not_unlimited(self):
        ledger = self.register(kind="diagnostic", outcome="blocked")
        second = dict(ledger["attempts"][0], id="two")
        ledger["attempts"].append(second)
        self.assertEqual(assess(ledger)["status"], "blocked")

    def test_unapproved_fscr_intake_remains_available(self):
        self.fixture.state["stage"] = "clarification"
        self.fixture.manifest["review"]["status"] = "pending"
        self.fixture.save()
        controls.check_fscr_stage(self.case)

    def test_reference_only_fscr_does_not_connect(self):
        self.fixture.state["stage"] = "clarification"
        self.fixture.state["modes"]["discovery"] = "reference_only"
        self.fixture.manifest["review"]["status"] = "pending"
        self.fixture.save()
        with self.assertRaises(ValueError):
            controls.check_fscr_stage(self.case)

    def test_native_failure_automatically_stops_next_change_with_empty_manual_index(self):
        rc, _, process, _ = self.invoke_launcher(['do-modify-node'], NativeProcess(b'{"ok":false}'))
        self.assertEqual(rc, 2)
        process.assert_called_once()
        self.save_control()  # Still empty; automatic stop must not depend on manual registration.
        rc, prepare, process, output = self.invoke_launcher(['do-modify-node'])
        self.assertEqual(rc, 2)
        self.assertEqual(json.loads(output)['errorCode'], 'NATIVE_OUTCOME_STOP')
        prepare.assert_not_called()
        process.assert_not_called()

    def test_repeated_metadata_failures_stop_same_operation_but_allow_different_readback(self):
        for _ in range(3):
            self.invoke_launcher(['get-synthetic'], NativeProcess(b'{"ok":false}'))
        rc, _, process, output = self.invoke_launcher(['get-synthetic'])
        self.assertEqual(rc, 2)
        self.assertEqual(json.loads(output)['errorCode'], 'NATIVE_OUTCOME_STOP')
        process.assert_not_called()
        rc, _, process, _ = self.invoke_launcher(['get-different-readback'])
        self.assertEqual(rc, 0)
        process.assert_called_once()
