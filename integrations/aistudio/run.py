"""Prepare workspace settings from the central master, then invoke Oracle's CLI."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


FRAMEWORK_ROOT = Path(__file__).resolve().parents[2]
REQUIRED_KEYS = {
    "aistudio.fa-host", "aistudio.clientId", "aistudio.orchestratorTokenUrl",
    "aistudio.primaryScope", "aistudio.redirectUri", "aistudio.tenant",
}
ALLOWED_KEYS = REQUIRED_KEYS | {"aistudio.dev-mode", "aistudio.fa-user"}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def validate_settings(data: bytes) -> None:
    values: dict[str, str] = {}
    for line in data.decode("utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith(("#", "!")):
            continue
        if "=" not in line:
            raise ValueError("Connection settings must use one key=value per line")
        key, value = (part.strip() for part in line.split("=", 1))
        if key not in ALLOWED_KEYS:
            raise ValueError("Unrecognized or sensitive setting; review the central file")
        if key in values:
            raise ValueError("Duplicate connection setting; normalize the central file")
        values[key] = value
    if any(not values.get(key) for key in REQUIRED_KEYS):
        raise ValueError("Central AI Studio settings are incomplete")
    if values.get("aistudio.dev-mode", "").lower() != "false":
        raise ValueError("This connection launcher requires explicit OAuth mode")


def atomic_write(path: Path, data: bytes) -> None:
    temporary: str | None = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
            temporary = handle.name
            handle.write(data)
        os.replace(temporary, path)
    finally:
        if temporary and Path(temporary).exists():
            Path(temporary).unlink()


def prepare_workspace(master: Path, workspace: Path, package_roots: list[Path],
                      project_root: Path) -> Path:
    master, workspace, project_root = master.resolve(), workspace.resolve(), project_root.resolve()
    if not workspace.is_relative_to(project_root) or workspace == project_root:
        raise ValueError("Select a use-case Studio workspace under the project folder")
    for package in package_roots:
        package = package.resolve()
        if workspace.is_relative_to(package) or master.is_relative_to(package):
            raise ValueError("Package repositories cannot contain writable connection files")
    data = master.read_bytes()
    validate_settings(data)
    workspace.mkdir(parents=True, exist_ok=True)
    target = workspace / "env.properties"
    receipt = workspace / ".hcm-connection.json"
    lock = workspace / ".hcm-connection.lock"
    try:
        lock.mkdir()
    except FileExistsError as exc:
        raise ValueError("Connection preparation is already active; inspect the workspace lock") from exc
    try:
        if target.is_symlink() or receipt.is_symlink():
            raise ValueError("Managed connection files must be ordinary local files")
        previous = json.loads(receipt.read_text(encoding="utf-8")) if receipt.exists() else {}
        current = target.read_bytes() if target.exists() else None
        if current is not None and current != data:
            if digest(current) != previous.get("managedDigest") or previous.get("master") != str(master):
                raise ValueError("Workspace settings differ from the master; reconcile them before continuing")
        if current != data:
            atomic_write(target, data)
        atomic_write(receipt, (json.dumps({"master": str(master), "managedDigest": digest(data)}, indent=2) + "\n").encode())
        return target
    finally:
        lock.rmdir()


def check_command_quality(command: list[str], workspace: Path, node_runtime: str):
    """Fail before configuration/network work for assessed validation/save commands."""
    operations = {"validate-workflow", "do-save-workflow", "validate-bo", "do-save-bo"}
    if not command or command[0] not in operations or "--help" in command:
        return None
    files = []
    for index, arg in enumerate(command):
        if arg == "--file":
            if index+1 < len(command) and not command[index+1].startswith("--"):
                files.append(command[index+1])
        elif arg.startswith("--file="):
            files.append(arg.split("=", 1)[1])
    if len(files) != 1 or not files[0]:
        return {"ok": False, "errorCount": 1, "issues": [{"rule": "file-argument", "message": "One unambiguous --file is required."}]}
    candidate = Path(files[0])
    if not candidate.is_absolute():
        candidate = workspace / candidate
    candidate = candidate.resolve()
    if not candidate.is_relative_to(workspace.resolve()):
        return {"ok": False, "errorCount": 1, "issues": [{"rule": "source-boundary", "message": "Artifact must stay inside the selected Studio workspace."}]}
    expected_suffix = ".wf" if "workflow" in command[0] else ".bo"
    if candidate.suffix.lower() != expected_suffix:
        return {"ok": False, "errorCount": 1, "issues": [{"rule": "artifact-type", "message": "Command/file artifact types differ."}]}
    spec = importlib.util.spec_from_file_location("_aistudio_artifact_quality", Path(__file__).with_name("quality.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.assess(candidate, node_runtime=node_runtime)


def check_builder_controls(command: list[str], workspace: Path, *, journal_lock_held=False):
    spec = importlib.util.spec_from_file_location("_hcm_builder_controls", FRAMEWORK_ROOT / "core/builder_controls.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.check(command, workspace, journal_lock_held=journal_lock_held)


def invoke_native(command, argv, workspace, node_runtime):
    spec = importlib.util.spec_from_file_location("_hcm_native_outcomes", FRAMEWORK_ROOT / "core/native_outcomes.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    def postcheck():
        if command[0] in {"do-save-workflow", "do-save-bo"}:
            quality = check_command_quality(command, workspace, node_runtime)
            if quality is not None and not quality["ok"]:
                return {"ok": False, "errorCode": "POST_SAVE_QUALITY_FAILED",
                        "remoteSaveMayHaveSucceeded": True, "quality": quality}
        return None
    try:
        return module.execute(command, argv, workspace, popen=subprocess.Popen,
                              preflight=lambda: check_builder_controls(command, workspace, journal_lock_held=True),
                              postcheck=postcheck)
    except (OSError, ValueError):
        print(json.dumps({"ok": False, "errorCode": "NATIVE_JOURNAL_FAILURE",
                          "nativeMayHaveStarted": True, "automaticRetryAllowed": False}), file=sys.stderr)
        return 2


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, default=FRAMEWORK_ROOT / "project/local-setup/package-config.json")
    parser.add_argument("--workspace", type=Path)
    parser.add_argument("--prepare-only", action="store_true")
    parser.add_argument("command", nargs=argparse.REMAINDER, help="Use -- followed by the supported AI Studio command")
    args = parser.parse_args(argv)
    import runpy
    runpy.run_path(str(FRAMEWORK_ROOT / "core" / "turn_guard.py"))["verify_entry"]()
    config = json.loads(args.registry.read_text(encoding="utf-8"))
    studio = config["packages"]["aistudio"]
    workspace = args.workspace or Path(studio["workspace"])
    roots = [Path(config["packages"][name]["root"]) for name in ("fscr", "aistudio")]
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not args.prepare_only:
        quality = check_command_quality(command, workspace, config["runtimes"]["node"])
        if quality is not None and not quality["ok"]:
            print(json.dumps({"ok": False, "errorCode": "LOCAL_ARTIFACT_QUALITY_FAILED", "quality": quality}, indent=2))
            return 2
        control = check_builder_controls(command, workspace)
        if not control["ok"]:
            print(json.dumps(control, indent=2))
            return 2
    prepare_workspace(Path(studio["properties"]), workspace, roots, FRAMEWORK_ROOT / "project")
    if args.prepare_only:
        print("Central AI Studio settings verified and workspace copy prepared.")
        return 0
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        parser.error("Provide an AI Studio command after --, or use --prepare-only")
    script = Path(studio["root"]) / ".agents/skills/aistudio/scripts/aistudio.js"
    if not script.is_file():
        raise ValueError("Configured bundled AI Studio CLI was not found")
    # The installed skill and reviewed user scope remain authoritative for commands.
    return invoke_native(command, [config["runtimes"]["node"], str(script), *command], workspace,
                         config["runtimes"]["node"])


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError) as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        raise SystemExit(2)
