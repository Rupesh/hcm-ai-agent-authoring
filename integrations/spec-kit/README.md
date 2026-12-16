# Spec Kit integration for HCM AI Agent authoring

Stage one packages an original, optional [Spec Kit extension](https://github.github.io/spec-kit/extensions/developing.html) for Codex. Use `$speckit-hcm-authoring-intake` to bring an explicitly selected requirement into the existing HCM router. A Spec Kit draft file is one supported source alongside ordinary requirement text and files. Spec Kit provides command packaging and registration. The HCM repo owns requirements, functional decisions, approvals and the AI Studio handoff.

Stage 2 adds `$speckit-hcm-authoring-review` for an explicitly requested, advisory review after discussion. See [the offer and evidence process](../../authoring/spec-kit-review.md). Both commands are prompt-only. There are no hooks or automatic invocations. Existing standalone CLI projects can refresh both commands separately.

## Stage 3 managed provisioning

Open the trusted project root in Codex. Git and the offline package deliver two HCM prompt skills under `.agents/skills`, both with implicit invocation disabled. The same release carries the command sources, extension manifest and [compatibility pins](compatibility.json). The HCM extension is prompt-only. No Specify binary, network, package installation, login or global skill installation is required for these two commands. This does not install the full upstream development workflow. Use the existing framework Python runtime.

At the first substantive requirement discussion in a workspace, silently run `python -B integrations/spec-kit/healthcheck.py` once. It checks only deployment files. Never run the CLI, load the review prompt into the conversation, or inspect cases during provisioning. For a missing registration in an authorized writable managed checkout run `python -B integrations/spec-kit/bootstrap.py --repair-missing` and recheck. This restores only missing pinned files. A read-only complete checkout needs no repair. A partial checkout without the helper, an incompatible release, concurrent installation, denied access or mismatched files must fall back to normal authoring. Explain the unavailable option briefly at the offer. Do not ask functional users to resolve it.

### Operations and recovery

The installer uses an exclusive directory lock and no-clobber hard links. A competing writer must recheck health after the first finishes. On failure the installer removes only its own unchanged new files. For a stale lock verify no process is active before administrator cleanup. Preserve conflicting files for investigation. Restore a trusted complete release or revert the checkout as a unit, then recheck. Do not mix registered commands across releases. Health verifies file integrity relative to a trusted checkout, not the identity of the checkout publisher.

Use [the consent process](../../authoring/spec-kit-review.md) before every review. File availability cannot grant consent. A reservation prevents a second start for that case version, including after an interruption. Preserve the receipt and investigate incomplete runs instead of retrying silently. Ordinary decline and explanation require no review command.

## Optional administrator compatibility test on Windows

Only for administrators explicitly testing the upstream CLI, outside the functional workflow. Do not run this as a startup step. Use an isolated registration project. Do not expose the resulting general-purpose skills to functional users.

Run from the HCM AI Agent authoring checkout with Python 3.11+ and the Codex CLI available. The commands use the pinned [Specify CLI 1.4.5](https://pypi.org/project/specify-cli/1.4.5/) in an isolated virtual environment. Package acquisition requires access to an approved package index or locally supplied wheels. Registration uses a disposable project under the ignored `tmp/` directory. Use a fresh directory name on subsequent runs.

```powershell
$hcmRoot = (Get-Location).Path
$stageRoot = Join-Path $hcmRoot 'tmp/speckit-stage2-check'
if (Test-Path -LiteralPath $stageRoot) { throw 'Choose a fresh stage-two directory.' }
python -m venv (Join-Path $stageRoot 'venv')
if ($LASTEXITCODE -ne 0) { throw 'Could not create the Spec Kit virtual environment.' }
$stagePython = Join-Path $stageRoot 'venv/Scripts/python.exe'
$specify = Join-Path $stageRoot 'venv/Scripts/specify.exe'
& $stagePython -m pip install 'specify-cli==1.4.5'
if ($LASTEXITCODE -ne 0) { throw 'Could not install the pinned Specify CLI.' }
$registration = Join-Path $stageRoot 'codex-registration'
& $specify init $registration --integration codex --script ps
if ($LASTEXITCODE -ne 0) { throw 'Spec Kit could not initialize the registration project.' }
Push-Location -LiteralPath $registration
try {
    & $specify extension add --dev (Join-Path $hcmRoot 'integrations/spec-kit')
    if ($LASTEXITCODE -ne 0) { throw 'Spec Kit could not register the HCM extension.' }
    if (!(Test-Path -LiteralPath '.agents/skills/speckit-hcm-authoring-review/SKILL.md' -PathType Leaf)) {
        throw 'The Codex review skill is missing.'
    }
    & $specify extension list
    if ($LASTEXITCODE -ne 0) { throw 'Spec Kit could not list registered extensions.' }
    if (!(Test-Path -LiteralPath '.agents/skills/speckit-hcm-authoring-intake/SKILL.md' -PathType Leaf)) {
        throw 'The Codex intake skill is missing.'
    }
} finally {
    Pop-Location
}
```

Open that registration project in Codex for the optional invocation check. Invoke `$speckit-hcm-authoring-intake` with the absolute HCM checkout path and an explicit synthetic source. For a wiring-only check, omit the source and expect a request for it before any case writes. The expected registration location follows the [Spec Kit Codex integration](https://github.github.io/spec-kit/integrations/codex.html).

For an existing Spec Kit project with the Codex integration active, an administrator can instead run `specify extension add --dev <absolute-path-to-hcm-authoring>/integrations/spec-kit` from that project. On command changes, review the source diff, remove the old registered copy and install the updated local copy. For rollback, run `specify extension remove hcm-authoring` in the same registration project and check that the generated skill is gone. HCM cases can continue through the regular Codex chat entry point. [Extension setup and removal](https://github.github.io/spec-kit/extensions/cli.html)

For this optional integration, validate registration/removal/reinstall against the selected Specify and Python versions in a disposable project. Verify removal preserves unrelated skills and reinstall produces one copy of each HCM command with the expected prompt body. Repeat after source/version changes. The framework offline suite does not establish real Specify registration or live Codex invocation.

## Stage boundary

Stage one verifies that the pinned package can register and remove the command on Windows and that the exported skill routes to the HCM contracts. Functional intake remains subject to the existing optional FSCR checkpoint and exact-version HCM review. The development setup uses native Windows processes and requires no container runtime or persistent service. A separately authorized second stage can exercise document intake, setup mapping and Workflow/App acceptance using a synthetic HCM example.
