"""Managed-route preflight; local declarations are not authenticated permissions."""
import hashlib
import importlib.util
import json
from pathlib import Path, PureWindowsPath


def load_module(name):
    spec = importlib.util.spec_from_file_location("_hcm_" + name, Path(__file__).with_name(name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate control JSON key")
        result[key] = value
    return result


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)


def local_file(case, value):
    if not isinstance(value, str) or not value or "\\" in value:
        raise ValueError("Expected a case-relative evidence path")
    if Path(value).is_absolute() or PureWindowsPath(value).drive or ".." in Path(value).parts:
        raise ValueError("Evidence path escapes case")
    path = (case / value).resolve(strict=True)
    if not path.is_relative_to(case) or not path.is_file():
        raise ValueError("Evidence must be a file inside the case")
    return path


def inspection(command):
    return bool(command) and ("--help" in command or command[0] == "help" or
                             command[0].startswith(("get-", "list-", "describe-")) or
                             command[0] == "search-business-objects" or
                             command[0] in {"authenticate", "whoami", "validate-workflow", "validate-bo"})


def check(command, studio, *, journal_lock_held=False):
    """Block managed changes/runs on stale instruction or registered investigation stops."""
    # Help, authentication and the existing local validators do not authorize a
    # business domain. Connected discovery and every change/run require scope.
    safe_inspection = bool(command) and ('--help' in command or command[0] in {
        'help','authenticate','whoami','validate-workflow','validate-bo'})
    if not safe_inspection:
        try:
            load_module('scope_policy').check_workspace(Path(studio).resolve(strict=True).parent)
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            return {'ok':False,'errorCode':'SCOPE_POLICY_BLOCKED','reason':str(exc)}
    if inspection(command):
        if (command[0].startswith(("get-", "list-", "describe-")) or command[0] == "search-business-objects") and "--help" not in command:
            return load_module("native_outcomes").check_journal(
                studio, lock_held=journal_lock_held, operation_filter=command[0])
        return {"ok": True, "disposition": "inspection_only"}
    try:
        if not command:
            raise ValueError("Missing command")
        studio = Path(studio).resolve(strict=True)
        if studio.name != "studio":
            raise ValueError("Managed builder requires the case studio/ workspace")
        case = studio.parent
        readiness = load_module("readiness").assess(case, "instruction_handoff")
        if not readiness["ready"]:
            return {"ok": False, "errorCode": "INSTRUCTION_HANDOFF_REQUIRED",
                    "marker": readiness.get("marker")}
        manifest = read_json(case / "readiness.json")
        if manifest.get("builderRoute") != "aistudio" or manifest.get("artifactProfile") not in {
            "workflow", "agentic_application"
        }:
            raise ValueError("No executable aistudio route for this profile")
        state = read_json(case / "state.json")
        mode = state.get("modes", {}).get("artifacts")
        if mode not in {"local_build", "connected_build_test"}:
            raise ValueError("Artifact changes/runs are deferred by the case mode")
        # These operations can contact the environment even when test input is synthetic.
        if mode != "connected_build_test" and (command[0].startswith(
            ("run-", "record-", "do-save-", "do-fetch-")
        ) or load_module("atlas_effects").runtime_required(command)):
            raise ValueError("Connected execution is deferred by the case mode")
        automatic = load_module("native_outcomes").check_journal(studio, lock_held=journal_lock_held)
        if not automatic["ok"]:
            return automatic
        control_path = case / "builder-control.json"
        if control_path.resolve(strict=True).parent != case:
            raise ValueError("Builder control must be a case-local file")
        control = read_json(control_path)
        if not isinstance(control, dict) or set(control) != {"policyVersion", "investigations"}:
            raise ValueError("Malformed builder control index")
        if control["policyVersion"] != "builder-controls-1.0" or not isinstance(control["investigations"], list):
            raise ValueError("Unknown builder control policy")
        boundaries = set()
        for reference in control["investigations"]:
            if not isinstance(reference, dict) or set(reference) != {"path", "sha256"}:
                raise ValueError("Malformed investigation reference")
            path = local_file(case, reference["path"])
            data = path.read_bytes()
            if hashlib.sha256(data).hexdigest() != reference["sha256"]:
                raise ValueError("Investigation ledger changed; reconcile its registered fingerprint")
            ledger = json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique_object)
            result = load_module("builder_investigation").assess(ledger)
            boundary = result["boundaryId"]
            if boundary in boundaries or ledger["builderRoute"] != "aistudio" or ledger["artifactProfile"] != manifest["artifactProfile"]:
                raise ValueError("Duplicate boundary or mismatched investigation route/profile")
            boundaries.add(boundary)
            for attempt in ledger["attempts"]:
                for ref in attempt["evidenceRefs"]:
                    local_file(case, ref)
            if result["status"] not in {"observed_pass", "bounded_triage"}:
                return {"ok": False, "errorCode": "BUILDER_INVESTIGATION_STOP", "assessment": result}
        try:
            gate = load_module('readiness')
            proof, _, _ = gate.prompt_assurance(case)
            if (command[0].startswith(('run-', 'record-', 'do-save-', 'publish-', 'deploy-'))
                    or load_module('atlas_effects').runtime_required(command)):
                filename = load_module('atlas_effects').option(command, '--file')
                if command[0].startswith('do-save-') and not filename:
                    raise ValueError('A single reviewed definition is required for save')
                gate.implementation_check(case, proof, target=studio / filename if filename else None)
        except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
            return {"ok": False, "errorCode": "FINAL_PROMPT_REQUIRED", "reason": str(exc)}
        return {"ok": True, "disposition": "managed_preflight_passed",
                "grantsExecutionPermission": False}
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        return {"ok": False, "errorCode": "BUILDER_CONTROL_INVALID", "reason": str(error)}


def check_fscr_stage(case):
    """Guard the solution-owned FSCR adapter, without invoking FSCR."""
    case = Path(case).resolve(strict=True)
    load_module('scope_policy').check_workspace(case)
    state = read_json(case / "state.json")
    if state.get("modes", {}).get("discovery") != "authorized_read_only":
        raise ValueError("Connected FSCR discovery is deferred by the case mode")
    if state.get("stage") not in {"intake", "clarification", "configuration_verification", "design_review"}:
        raise ValueError("FSCR setup discovery is restricted to pre-handoff authoring")
    if load_module("readiness").assess(case, "instruction_handoff").get("ready"):
        raise ValueError("INSTRUCTION_COMPLETE: technical discovery belongs to the assigned builder")
