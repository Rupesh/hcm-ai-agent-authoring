# Spec Kit integration for HCM AI Agent authoring

Stage one packages an original, optional [Spec Kit extension](https://github.github.io/spec-kit/extensions/developing.html) for Codex. Use `$speckit-hcm-authoring-intake` to bring an explicitly selected requirement into the existing HCM router. A Spec Kit draft file is one supported source alongside ordinary requirement text and files. Spec Kit provides command packaging and registration. The HCM repo owns requirements, functional decisions, approvals and the AI Studio handoff.

Stage 2 adds `$speckit-hcm-authoring-review` for an explicitly requested, advisory review after discussion. See [the offer and evidence process](../../authoring/spec-kit-review.md). Both commands are prompt-only. There are no hooks or automatic invocations. Refresh existing registrations to expose both commands.

## Windows setup and registration check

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
