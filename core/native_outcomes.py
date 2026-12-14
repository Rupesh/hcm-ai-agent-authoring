"""Local native-call journal and conservative outcome adapter. No retry or remote client."""
import codecs
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PureWindowsPath
import re
import subprocess
import sys
import threading
import time
import uuid

LIMIT = 1024 * 1024
CHILD_EXIT_TIMEOUT = 5
PIPE_DRAIN_TIMEOUT = 5


def stamp():
    return datetime.now(timezone.utc).isoformat()


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate control key")
        result[key] = value
    return result


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data):
    """Flush a new record before publishing it; never replace an earlier record."""
    temporary = path.with_suffix(".pending")
    with temporary.open("x", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    # Link publishes without clobber, including on Windows; unsupported filesystems fail closed.
    os.link(temporary, path)
    try:
        temporary.unlink()
    except OSError:
        # Publication committed. Preserve the harmless pending copy; never rerun native work.
        pass


def journal_root(studio, create=False):
    studio = Path(studio).resolve(strict=True)
    root = studio / ".hcm-native-outcomes"
    if root.exists() and (root.resolve() != root or not root.is_dir()):
        raise ValueError("Journal must be an ordinary workspace directory")
    if create:
        root.mkdir(exist_ok=True)
    return root


def operation(command):
    value = command[0] if command else "unknown"
    return value if re.fullmatch(r"[a-z][a-z0-9-]{0,95}", value) else "unknown"


def effect_class(command):
    op = operation(command)
    if "--help" in command or op == "help":
        return "inspection"
    spec = importlib.util.spec_from_file_location("_atlas_effects", Path(__file__).with_name("atlas_effects.py"))
    atlas = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(atlas)
    if atlas.runtime_required(command):
        return "runtime"
    if op.startswith(("run-", "record-")):
        return "runtime"
    if op.startswith(("do-save-", "publish-", "deploy-")):
        return "remote_write"
    if op.startswith(("get-", "list-", "describe-", "validate-")) or op in {"whoami", "help", "authenticate", "search-business-objects"} or "--help" in command:
        return "inspection"
    # Unknown commands may perform writes. Do not infer safety from an arbitrary name.
    return "potential_write"


def classify(returncode, stdout, stderr, op, truncated=False):
    """Inspect result envelopes, not arbitrary business text or echoed request payloads."""
    if returncode != 0:
        return {"outcome": "fail", "reason": "process_exit", "nativeReturnCode": returncode}
    if truncated:
        return {"outcome": "blocked", "reason": "output_exceeds_assessed_limit", "nativeReturnCode": 0}
    def framed(text):
        return "\n".join(line for line in text.splitlines()
                         if line.strip() and not line.startswith("[aistudio-auth]"))
    native_stdout, native_stderr = framed(stdout), framed(stderr)
    first = next(iter(native_stdout.splitlines()), "").strip()
    summary = re.fullmatch(r"Workflow Test:\s*(PASSED|FAILED|BLOCKED)", first)
    decoder = json.JSONDecoder(object_pairs_hook=unique)
    envelopes = []
    malformed = False
    # Accept only framed native envelopes, never JSON snippets in a human data preview.
    streams = [native_stderr] if summary else [native_stdout, native_stderr]
    for stream in streams:
        cursor = 0
        while cursor < len(stream):
            segment = stream[cursor:].lstrip()
            if not segment:
                break
            try:
                value, consumed = decoder.raw_decode(segment)
                if not isinstance(value, dict):
                    raise ValueError("Native envelope must be an object")
                envelopes.append(value)
                cursor = len(stream) - len(segment) + consumed
            except ValueError:
                malformed = True
                break
    states = []
    if malformed:
        states.append("blocked")
    if summary:
        for value in re.findall(r"(?m)^Workflow Test:\s*(PASSED|FAILED|BLOCKED)\s*$", native_stdout):
            states.append({"PASSED": "pass", "FAILED": "fail", "BLOCKED": "blocked"}[value])
    def inspect(value):
        if not isinstance(value, dict):
            return
        for flag in ("ok", "success", "passed"):
            if flag in value and type(value[flag]) is not bool:
                states.append("blocked")
            elif value.get(flag) is False:
                states.append("fail")
            elif value.get(flag) is True:
                states.append("pass")
        status = value.get("status")
        if isinstance(status, str):
            status = status.lower()
            if status in {"failed", "failure", "error", "rejected"}:
                states.append("fail")
            elif status in {"needs-model-test-data", "needs-judge", "needs-route-review", "authoring-required"}:
                states.append("continuation_required")
            elif status in {"blocked", "incomplete", "unconfirmed", "cancelled", "canceled", "running", "pending", "queued", "started", "not_run", "timeout", "timed_out"}:
                states.append("blocked")
            elif status in {"passed", "success", "succeeded", "completed"}:
                states.append("pass")
            elif op.startswith(("run-", "record-")):
                states.append("blocked")
        elif "status" in value:
            states.append("blocked")
        if "finalSummaryAllowed" in value:
            if type(value["finalSummaryAllowed"]) is not bool:
                states.append("blocked")
            elif value["finalSummaryAllowed"] is False:
                states.append("continuation_required")
        continuation = value.get("requiredContinuation")
        if isinstance(continuation, dict) and continuation.get("blocking") is True:
            states.append("continuation_required")
        if "errorCount" in value and (type(value["errorCount"]) is not int or value["errorCount"] < 0):
            states.append("blocked")
        for counter in ("failed", "failedCount", "failureCount"):
            if counter in value:
                if type(value[counter]) is not int or value[counter] < 0:
                    states.append("blocked")
                elif value[counter] > 0:
                    states.append("fail")
        if value.get("error") or (isinstance(value.get("errorCount"), int) and value["errorCount"] > 0):
            states.append("fail")
        if value.get("skipped"):
            states.append("blocked")
        # Restrict traversal to native control/result containers, excluding payload employee data.
        for key in ("result", "summary", "validation", "deterministic"):
            inspect(value.get(key))
    for value in envelopes:
        inspect(value)
    if states:
        outcome = ("fail" if "fail" in states else "blocked" if "blocked" in states else
                   "continuation_required" if "continuation_required" in states else "pass")
        reason = "native_result_or_summary" if envelopes or summary else "unrecognized_native_output"
        return {"outcome": outcome, "reason": reason, "nativeReturnCode": 0}
    return {"outcome": "blocked", "reason": "unrecognized_native_output", "nativeReturnCode": 0}


def _assess(ledger):
    spec = importlib.util.spec_from_file_location("_auto_investigation", Path(__file__).with_name("builder_investigation.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.assess(ledger)


def validate_record(started, outcome, identifier):
    """Validate every terminal record, including successful records with no ledger."""
    if not isinstance(started, dict) or not isinstance(outcome, dict) or not re.fullmatch(r"[a-f0-9]{32}", identifier):
        raise ValueError("Invalid journal record")
    for value in (started, outcome):
        if value["schemaVersion"] != "1.0" or value["attemptId"] != identifier or operation([value["operation"]]) != value["operation"]:
            raise ValueError("Unknown journal version/identity")
    categories = {"inspection", "runtime", "remote_write", "potential_write"}
    if started["effectClass"] not in categories or outcome["operation"] != started["operation"]:
        raise ValueError("Invalid journal operation class")
    for value in (started["startedAtUtc"], outcome["finishedAtUtc"]):
        if not isinstance(value, str) or datetime.fromisoformat(value).utcoffset() is None:
            raise ValueError("Journal timestamps must include timezone")
    if not isinstance(outcome["startedSha256"], str) or not re.fullmatch(r"[a-f0-9]{64}", outcome["startedSha256"]):
        raise ValueError("Invalid starting fingerprint")
    status, code, effect = outcome["outcome"], outcome["nativeReturnCode"], outcome["sideEffectState"]
    if status not in {"pass", "fail", "blocked", "process_completed", "continuation_required"}:
        raise ValueError("Unknown normalized outcome")
    if code is not None and type(code) is not int:
        raise ValueError("Invalid native exit code")
    began = outcome["nativeStarted"]
    if type(began) is not bool and began != "unconfirmed":
        raise ValueError("Invalid native-start state")
    if effect not in {"none", "possible", "confirmed"} or not isinstance(outcome["reason"], str) or not outcome["reason"]:
        raise ValueError("Missing side-effect/reason evidence")
    duration = outcome["durationMs"]
    if not (type(duration) is int and duration >= 0) and not (duration is None and outcome["reason"] == "interrupted_execution_recovered"):
        raise ValueError("Invalid measured duration")
    local_state = outcome.get("localProcessState")
    if local_state is not None and local_state not in {"exited", "not_started", "unconfirmed"}:
        raise ValueError("Unknown local process state")
    if began is False and (effect != "none" or code is not None or local_state not in {None, "not_started"}):
        raise ValueError("Inconsistent failed launch")
    if status in {"pass", "process_completed", "continuation_required"} and (code != 0 or began is not True or local_state not in {None, "exited"}):
        raise ValueError("Unconfirmed process cannot be successful")
    if started["effectClass"] == "inspection" and effect != "none":
        raise ValueError("Inconsistent inspection effect")
    if began is not False and started["effectClass"] != "inspection" and effect == "none":
        raise ValueError("Missing possible write effects")
    if status == "pass" and started["effectClass"] == "remote_write" and effect != "confirmed":
        raise ValueError("Successful save must retain confirmed write")
    if status == "process_completed" and started["effectClass"] != "inspection":
        raise ValueError("Administrative completion cannot cover a write")


def check_journal(studio, lock_held=False, operation_filter=None, local_only=False):
    """Automatic journals are scanned independently of the editable manual index."""
    try:
        root = journal_root(studio)
        if not root.exists():
            return {"ok": True}
        if (root / ".execution-lock").exists() and not lock_held:
            return {"ok": False, "errorCode": "NATIVE_EXECUTION_UNFINISHED"}
        groups = {}
        for directory in sorted(root.iterdir()):
            if directory.name.startswith("."):
                continue
            if not directory.is_dir() or directory.resolve() != directory:
                raise ValueError("Invalid journal entry")
            started = read(directory / "started.json")
            if not (directory / "outcome.json").exists():
                return {"ok": False, "errorCode": "NATIVE_EXECUTION_UNFINISHED"}
            outcome = read(directory / "outcome.json")
            validate_record(started, outcome, directory.name)
            if outcome["startedSha256"] != sha(directory / "started.json") or outcome["attemptId"] != directory.name or started["attemptId"] != directory.name:
                raise ValueError("Journal identity/fingerprint mismatch")
            if outcome["operation"] != started["operation"] or outcome["outcome"] not in {"pass", "fail", "blocked", "process_completed", "continuation_required"}:
                raise ValueError("Malformed normalized outcome")
            ledger = outcome.get("failureLedger")
            if (outcome["outcome"] in {"fail", "blocked"} or started["effectClass"] == "runtime") and not ledger:
                raise ValueError("Missing automatic failure ledger")
            if ledger:
                attempt = ledger["attempts"][0]
                ref = (directory / "outcome.json").relative_to(Path(studio).resolve().parent).as_posix()
                expected = "blocked" if outcome["outcome"] == "continuation_required" else outcome["outcome"]
                if (ledger["boundaryId"] != "native." + started["operation"] or len(ledger["attempts"]) != 1 or
                        attempt["id"] != directory.name or attempt["outcome"] != expected or
                        attempt["sideEffectState"] != outcome["sideEffectState"] or attempt["evidenceRefs"] != [ref]):
                    raise ValueError("Automatic ledger/outcome mismatch")
                _assess(ledger)  # Validate before accepting even a reviewed resolution.
            if (directory / "resolution-amendment.json").exists() and not (directory / "resolution.json").exists():
                raise ValueError("Amendment has no original resolution")
            if (directory / "resolution.json").exists():
                resolution = read(directory / "resolution.json")
                if (directory / "resolution-amendment.json").exists():
                    amendment = read(directory / "resolution-amendment.json")
                    if amendment["priorResolutionSha256"] != sha(directory / "resolution.json"):
                        raise ValueError("Original resolution changed after amendment")
                    resolution = amendment
                case = Path(studio).resolve().parent
                ref = resolution["evidence"]["path"]
                if not isinstance(ref, str) or "\\" in ref or PureWindowsPath(ref).drive or Path(ref).is_absolute() or ".." in Path(ref).parts:
                    raise ValueError("Invalid resolution evidence path")
                evidence = (case / ref).resolve(strict=True)
                if not evidence.is_relative_to(case) or evidence.is_relative_to(root) or resolution["evidence"]["sha256"] != sha(evidence):
                    raise ValueError("Invalid resolution evidence fingerprint")
                if resolution["outcomeSha256"] != sha(directory / "outcome.json") or not resolution["reviewer"].strip() or not resolution["reason"].strip():
                    raise ValueError("Invalid technical reconciliation")
                continue
            if outcome.get("localProcessState") == "unconfirmed":
                return {"ok": False, "errorCode": "NATIVE_EXECUTION_UNFINISHED"}
            if local_only:
                continue
            if operation_filter is not None and started["operation"] != operation_filter:
                continue
            if ledger:
                key = ledger["boundaryId"]
                combined = groups.setdefault(key, {**ledger, "attempts": []})
                combined["attempts"].extend(ledger["attempts"])
        for ledger in groups.values():
            result = _assess(ledger)
            if result["status"] not in {"observed_pass", "bounded_triage"}:
                return {"ok": False, "errorCode": "NATIVE_OUTCOME_STOP", "assessment": result}
        return {"ok": True}
    except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError, RecursionError):
        return {"ok": False, "errorCode": "NATIVE_JOURNAL_INVALID"}


def reconcile(studio, attempt_id, evidence_path, reviewer, reason):
    """Append a technical reconciliation; never rerun, edit or remove the original outcome."""
    studio = Path(studio).resolve(strict=True)
    root = journal_root(studio)
    if not re.fullmatch(r"[a-f0-9]{32}", attempt_id):
        raise ValueError("Invalid attempt identity")
    lock = root / ".execution-lock"
    lock.mkdir()  # Own the execution mutex for the entire reconciliation transaction.
    try:
        _reconcile_locked(studio, root, attempt_id, evidence_path, reviewer, reason)
    finally:
        lock.rmdir()


def amend_reconciliation(studio, attempt_id, evidence_path, reviewer, reason):
    """Append one evidence-pinned correction without replacing original journal records."""
    studio = Path(studio).resolve(strict=True)
    if not re.fullmatch(r"[a-f0-9]{32}", attempt_id):
        raise ValueError("Invalid attempt identity")
    root = journal_root(studio)
    lock = root / ".execution-lock"
    lock.mkdir()
    try:
        directory = root / attempt_id
        if not (directory / "resolution.json").is_file() or (directory / "resolution-amendment.json").exists():
            raise ValueError("One existing resolution and no prior amendment required")
        original = read(directory / "resolution.json")
        if original["outcomeSha256"] != sha(directory / "outcome.json"):
            raise ValueError("Original resolution does not match immutable outcome")
        _reconcile_locked(studio, root, attempt_id, evidence_path, reviewer, reason, amend=True)
    finally:
        lock.rmdir()


def _reconcile_locked(studio, root, attempt_id, evidence_path, reviewer, reason, amend=False):
    directory = root / attempt_id
    if directory.resolve(strict=True) != directory:
        raise ValueError("Invalid attempt directory")
    case = studio.parent
    value = Path(evidence_path)
    evidence = (value if value.is_absolute() else case / value).resolve(strict=True)
    if not evidence.is_relative_to(case) or evidence.is_relative_to(root) or not evidence.is_file() or not reviewer.strip() or not reason.strip():
        raise ValueError("Case-local independent evidence, reviewer and reason are required")
    started = read(directory / "started.json")
    if started["attemptId"] != attempt_id:
        raise ValueError("Attempt identity mismatch")
    outcome_path = directory / "outcome.json"
    if not outcome_path.exists():
        effect = "none" if started["effectClass"] == "inspection" else "possible"
        outcome = {"schemaVersion": "1.0", "attemptId": attempt_id, "operation": started["operation"],
                   "startedSha256": sha(directory / "started.json"), "finishedAtUtc": stamp(),
                   "durationMs": None, "localProcessState": "unconfirmed",
                   "outcome": "blocked", "reason": "interrupted_execution_recovered", "nativeReturnCode": None,
                   "nativeStarted": "unconfirmed", "sideEffectState": effect,
                   "failureLedger": {"builderRoute": "aistudio", "artifactProfile": "recovery",
                       "boundaryId": "native." + started["operation"], "attempts": [{"id": attempt_id,
                           "kind": "initial", "outcome": "blocked", "sideEffectState": effect,
                           "evidenceRefs": [outcome_path.relative_to(case).as_posix()]}]}}
        write(outcome_path, outcome)
    outcome = read(outcome_path)
    validate_record(started, outcome, attempt_id)
    if outcome["startedSha256"] != sha(directory / "started.json"):
        raise ValueError("Starting record changed before reconciliation")
    target = directory / ("resolution-amendment.json" if amend else "resolution.json")
    write(target, {"outcomeSha256": sha(outcome_path), "reviewer": reviewer,
          "reason": reason, "evidence": {"path": evidence.relative_to(case).as_posix(), "sha256": sha(evidence)},
          "reviewedAtUtc": stamp(),
          **({"priorResolutionSha256": sha(directory / "resolution.json")} if amend else {})})


class Capture:
    def __init__(self):
        self.parts = []
        self.size = 0
        self.truncated = False

    def add(self, text):
        remaining = max(0, LIMIT - self.size)
        if remaining and text:
            self.parts.append(text[:remaining])
        self.size += len(text)
        self.truncated |= self.size > LIMIT

    def text(self):
        return "".join(self.parts)


def execute(command, argv, studio, popen=subprocess.Popen, preflight=None, postcheck=None):
    """Stream native output, store metadata only, and leave a stop on ambiguous execution."""
    studio = Path(studio).resolve(strict=True)
    root = journal_root(studio, create=True)
    lock = root / ".execution-lock"
    lock.mkdir()  # Exclusive, fail before native invocation. Never clear a pre-existing lock.
    directory = None
    process = None
    threads = []
    reason = None
    launch_uncertain = False
    local_exit_confirmed = False
    release_lock = True
    post_failure = None
    captures = [Capture(), Capture()]
    pump_errors = []
    op = operation(command)
    category = effect_class(command)
    started_clock = time.monotonic()
    profile = "setup"
    manifest = studio.parent / "readiness.json"
    try:
        local_guard = check_journal(studio, lock_held=True, local_only=True)
        if not local_guard["ok"]:
            print(json.dumps(local_guard))
            return 2
        if preflight:
            guard = preflight()
            if not guard["ok"]:
                print(json.dumps(guard))
                return 2
        if manifest.exists():
            profile = read(manifest).get("artifactProfile", "setup")
        identifier = uuid.uuid4().hex
        directory = root / identifier
        directory.mkdir()
        write(directory / "started.json", {"schemaVersion": "1.0", "attemptId": identifier,
              "operation": op, "effectClass": category, "startedAtUtc": stamp()})
        def pump(pipe, target, capture):
            decoder = codecs.getincrementaldecoder("utf-8")("replace")
            try:
                while True:
                    chunk = pipe.read1(8192)
                    if not chunk:
                        break
                    text = decoder.decode(chunk)
                    capture.add(text)
                    target.write(text)
                    target.flush()
                tail = decoder.decode(b"", final=True)
                capture.add(tail)
                target.write(tail)
            except Exception:
                pump_errors.append(True)
            finally:
                pipe.close()
        try:
            release_lock = False  # Launch/exit must be established before releasing exclusivity.
            process = popen(argv, cwd=studio, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            for pipe, target, capture in zip((process.stdout, process.stderr), (sys.stdout, sys.stderr), captures):
                thread = threading.Thread(target=pump, args=(pipe, target, capture), daemon=True)
                threads.append(thread)
                thread.start()
            returncode = process.wait()
            local_exit_confirmed = type(returncode) is int
            for thread in threads:
                thread.join(timeout=PIPE_DRAIN_TIMEOUT)
            release_lock = local_exit_confirmed and not any(t.is_alive() for t in threads)
            result = classify(returncode, captures[0].text(), captures[1].text(), op,
                              any(c.truncated for c in captures))
            if pump_errors or not release_lock:
                result = {"outcome": "blocked", "reason": "output_capture_incomplete", "nativeReturnCode": returncode}
            if result["outcome"] == "pass" and postcheck:
                post_failure = postcheck()
                if post_failure:
                    result.update(outcome="fail", reason="post_save_quality_failed")
        except BaseException as error:
            launch_uncertain = process is None and not isinstance(error, OSError)
            reason = "interrupted" if isinstance(error, KeyboardInterrupt) else "native_invocation_exception"
            if process is not None and not local_exit_confirmed:
                for action in (process.terminate, process.kill):
                    try:
                        action()
                    except OSError:
                        pass
                    try:
                        local_exit_confirmed = type(process.wait(timeout=CHILD_EXIT_TIMEOUT)) is int
                    except (Exception, KeyboardInterrupt):
                        local_exit_confirmed = False
                    if local_exit_confirmed:
                        break
            for thread in threads:
                thread.join(timeout=PIPE_DRAIN_TIMEOUT)
            release_lock = ((process is None and not launch_uncertain) or local_exit_confirmed) and not any(t.is_alive() for t in threads)
            result = {"outcome": "blocked" if process is not None else "fail", "reason": reason, "nativeReturnCode": None}
        effect = "possible" if (process is not None or launch_uncertain) and category != "inspection" else "none"
        if result["outcome"] == "pass" and category == "remote_write":
            effect = "confirmed"
        # Runtime success does not prove absence of email/other protected side effects.
        needs_ledger = result["outcome"] not in {"pass", "continuation_required"} or category == "runtime"
        if "--help" in command or op in {"help", "authenticate", "whoami"}:
            # For administrative/help output, exit status is only process-level evidence.
            if result["reason"] == "unrecognized_native_output" and process is not None and process.returncode == 0:
                result.update(outcome="process_completed", reason="administrative_process_exit_only")
                needs_ledger = False
        outcome = {"schemaVersion": "1.0", "attemptId": identifier, "operation": op,
                   "startedSha256": sha(directory / "started.json"), "finishedAtUtc": stamp(),
                   "durationMs": int((time.monotonic() - started_clock) * 1000),
                   "localProcessState": "exited" if local_exit_confirmed and release_lock else "unconfirmed" if process is not None or launch_uncertain else "not_started",
                   **result, "sideEffectState": effect, "nativeStarted": "unconfirmed" if launch_uncertain else process is not None}
        if needs_ledger:
            attempt = {"id": identifier, "kind": "initial", "outcome": "blocked" if result["outcome"] == "continuation_required" else result["outcome"],
                       "sideEffectState": effect, "evidenceRefs": [(directory / "outcome.json").relative_to(studio.parent).as_posix()]}
            outcome["failureLedger"] = {"builderRoute": "aistudio", "artifactProfile": profile,
                                        "boundaryId": "native." + op, "attempts": [attempt]}
        write(directory / "outcome.json", outcome)
        if post_failure:
            print(json.dumps(post_failure), file=sys.stderr)
        if result["outcome"] not in {"pass", "process_completed", "continuation_required"}:
            print(json.dumps({"ok": False, "errorCode": "NATIVE_OUTCOME_FAILED_OR_UNCONFIRMED", "attemptId": identifier}), file=sys.stderr)
            return 2
        return 0
    finally:
        if release_lock:
            lock.rmdir()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Append local technical reconciliation; performs no native invocation")
    parser.add_argument("operation", choices=["reconcile", "amend-reconciliation"])
    parser.add_argument("--studio", type=Path, required=True)
    parser.add_argument("--attempt", required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--reviewer", required=True)
    parser.add_argument("--reason", required=True)
    args = parser.parse_args()
    try:
        action = amend_reconciliation if args.operation == "amend-reconciliation" else reconcile
        action(args.studio, args.attempt, args.evidence, args.reviewer, args.reason)
        print(json.dumps({"ok": True, "nativeInvoked": False, "grantsExecutionPermission": False}))
    except (OSError, ValueError, TypeError, KeyError):
        print(json.dumps({"ok": False, "errorCode": "TECHNICAL_RECONCILIATION_REJECTED"}))
        raise SystemExit(2)
