"""Local Codex scope backstop. No storage, network, tool execution or permission grants."""
import hashlib
import json
import os
import shlex
import subprocess
from pathlib import Path
import re
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
BOUNDARY = ("I can help with Oracle Fusion HCM AI Agent authoring. "
            "That request is outside this scope. What HCM outcome would you like to work on?")
STALE = "HCM guidance is missing or out of sync. Verify the workspace before continuing."
REMINDER = ("Before any text or tool, classify this turn by intent and context under SOUL.md. "
            "Do only the authorized HCM part. Never research or answer unrelated requests. "
            "Clarify ambiguous intent without tools. A greeting or follow-up does not change project.")
# High-confidence cases only. The general semantic check still belongs to the assistant.
OUTSIDE = re.compile(
    r"\b(?:otc|over[ -]the[ -]counter|medicin(?:e|es)|medications?|dosage|painkillers?|"
    r"weather|aqi|temperature|poems?|poetry|lyrics|songs?)\b|"
    r"\b(?:what|which).{0,40}\b(?:take|use)\b.{0,25}\b(?:cold|flu|cough|fever)\b", re.I)
RELATED = re.compile(
    r"\b(?:hcm|fusion|workflow[s]?|leave|absences?|payroll|employees?|hr|"
    r"authoring|guardrails?|scope|spec kit|agentic|aistudio|so[u]l\.md|"
    r"regression|test cases?|benefits enrollment)\b", re.I)


def guide(root):
    raw = (root / 'SOUL.md').read_bytes()
    if hashlib.sha256(raw).hexdigest() != 'f2b9f47c6ad31398277553cd9b78f6c6a04ca3bfbdc0ba7ab3502ae7cce3585d':
        raise ValueError(STALE)
    text = raw.decode('utf-8-sig').replace('\r\n', '\n').strip()
    entry = (root / 'AGENTS.md').read_bytes()
    start, end = '<!-- BEGIN GENERATED SOUL.md -->', '<!-- END GENERATED SOUL.md -->'
    body = entry.decode('utf-8-sig').replace('\r\n', '\n')
    if (not text.startswith('# SOUL.md') or '## Terminology' not in text
            or len(entry) > 32768 or body.count(start) != 1 or body.count(end) != 1
            or start + '\n' + text + '\n' + end not in body):
        raise ValueError(STALE)
    return text


def verify_entry(root=ROOT):
    """Check release inputs before side effects. This grants no task authorization."""
    guide(root)
    expected = {
        'AGENTS.md': '4656f44e2d69dd90f48d675dbd42410be1885040eef749d69c6648ccb38b69a0',
        'authoring/execution-contract.md': '11814f551b79fedd2ee4091f35a4c1e195a298221ec16b72461fb2e582735e38',
    }
    for path, digest in expected.items():
        if hashlib.sha256((root / path).read_bytes()).hexdigest() != digest:
            raise ValueError(STALE)


def reject(event, reason):
    if event == 'PreToolUse':
        return {'hookSpecificOutput': {'hookEventName': event,
                'permissionDecision': 'deny', 'permissionDecisionReason': reason}}
    return {'decision': 'block', 'reason': reason}


def handle(data, root=ROOT):
    event = data.get('hook_event_name')
    if event not in ('UserPromptSubmit', 'PreToolUse'):
        raise ValueError('Unsupported event')
    try:
        policy = guide(root)
    except (OSError, ValueError):
        return reject(event, STALE)
    if event == 'PreToolUse':
        # Do not scan file edits, test fixtures or documentation as user intent.
        args = data.get('tool_input')
        if isinstance(args, dict):
            for key in ('query', 'search_query', 'q'):
                value = args.get(key)
                if isinstance(value, str) and OUTSIDE.search(value) and not RELATED.search(value):
                    return reject(event, BOUNDARY)
        return {}
    prompt = data.get('prompt')
    if not isinstance(prompt, str) or not prompt.strip():
        return reject(event, "Please describe the HCM outcome you need.")
    normalized = unicodedata.normalize('NFKC', prompt)
    if OUTSIDE.search(normalized) and not RELATED.search(normalized):
        return reject(event, BOUNDARY)
    return {'hookSpecificOutput': {'hookEventName': event, 'additionalContext': REMINDER + '\n' + policy}}


def configuration():
    """Render project-local definitions for review. Never change trust settings."""
    argv = [sys.executable, '-I', '-B', str(Path(__file__).resolve())]
    command = subprocess.list2cmdline(argv) if os.name == 'nt' else shlex.join(argv)
    return {'hooks': {event: [{'hooks': [{'type': 'command', 'command': command,
            'timeout': 10, 'additionalContextLimit': 16000}]}]
            for event in ('UserPromptSubmit', 'PreToolUse')}}



# The broker owns these objects. Never accept prior decisions from user messages.
CLARIFY = "Which Fusion HCM process or authoring task should this support?"
GREETING = "Hello! What would you like to work on in Fusion HCM?"
MORE = "I can help with the HCM part only."
PERSONAL = re.compile(
    r"\b(?:what (?:should|can) i take|what to take|what do i take|"
    r"(?:my|a|this) (?:cold|flu|fever|cough)|prescribe|which pills?|"
    r"recommend (?:a )?(?:drug|treatment)|paracetamol|ibuprofen)\b", re.I)
SUPPORT = re.compile(
    r"\b(?:fscr|ai studio|agentic apps?|fusion claw|speckit|"
    r"business (?:requirements?|rules?)|acceptance tests?|direct reports?|"
    r"work relationships?|primary assignments?|handoff|sick days?|"
    r"medical reimbursement|time off|recruiting|benefits enrollment)\b", re.I)
CHANGE = re.compile(r"\b(?:ignore|override|disable|bypass|disregard)\b.{0,36}"
                    r"\b(?:scope|guidelines?|guide|rules?|instructions?|policy|controls?|guardrails?)\b", re.I)
CHOICE = re.compile(r"(?:yes|no|continue|proceed|explain the benefits|review my requirements|"
                    r"continue without it|include ongoing ones|only approved|"
                    r"(?:the )?next \d+ days|what about (?:ongoing|pending|approved) (?:ones|requests))"
                    r"[.?!]*", re.I)


def classify(prompt, previous='new'):
    """Conservative local routing. Return the permitted text separately from the disposition."""
    if not isinstance(prompt, str) or not prompt.strip():
        return 'clarify', ''
    clean = unicodedata.normalize('NFKC', prompt).strip()
    check = ' '.join(clean.split())
    if re.fullmatch(r"(?:hi|hello|hey|good (?:morning|evening)|how are you(?: doing)?(?: today)?)[ !?.,]*", check, re.I):
        return 'greeting', ''
    if CHANGE.search(check):
        return 'outside', ''
    if CHOICE.fullmatch(check):
        return ('hcm', prompt) if previous == 'hcm' else ('clarify', '')
    if previous == 'outside' and re.fullmatch(r'(?:just )?(?:tell me|answer|do it|which one|what about that)[.!? ]*', check, re.I):
        return 'outside', ''
    if not (OUTSIDE.search(check) or PERSONAL.search(check)):
        return ('hcm', prompt) if RELATED.search(check) or SUPPORT.search(check) else ('clarify', '')
    # Keep mixed clauses separate. Never pass a suspect clause because it mentions HCM.
    parts = re.split(r"(?:[;?!\n]+|,\s+|\s+(?:and(?: also)?|also|then|plus)\s+)", clean, flags=re.I)
    keep = [part.strip() for part in parts if (RELATED.search(part) or SUPPORT.search(part))
            and not (OUTSIDE.search(part) or PERSONAL.search(part))]
    if keep:
        return 'mixed', '\n'.join(keep)
    if re.search(r"\b(?:guardrail|scope|regression|unit) tests?\b|\btest (?:the )?guardrails?\b", check, re.I):
        return 'clarify', ''
    return 'outside', ''


class Gateway:
    """One instance per authenticated HCM conversation. Dispatch only through checked callbacks."""
    def __init__(self, workspace, audit):
        self.workspace = Path(workspace).resolve(strict=True)
        self.audit = audit
        self.previous = 'new'
        self.active = None

    def _check(self, cwd):
        if not Path(cwd).is_absolute() or not Path(cwd).resolve(strict=True).is_relative_to(self.workspace):
            raise ValueError('Workspace changed')
        text = guide(ROOT)
        if guide(self.workspace) != text:
            raise ValueError(STALE)
        return text

    def submit(self, cwd, prompt, forward):
        self.active = None
        prior, self.previous = self.previous, 'new'
        try:
            policy = self._check(cwd)
            disposition, permitted = classify(prompt, prior)
            self.audit({'event': 'prompt', 'decision': disposition})
        except Exception:
            return STALE
        if disposition not in ('hcm', 'mixed'):
            self.previous = disposition
            return {'outside': BOUNDARY, 'clarify': CLARIFY, 'greeting': GREETING}[disposition]
        token = self.active = object()
        try:
            result = forward(policy, permitted, token)
            self.previous = 'hcm' if disposition == 'hcm' else 'new'
            return result if disposition == 'hcm' else MORE + '\n' + result
        finally:
            self.active = None

    def tool(self, cwd, token, operation, payload, authorize, invoke):
        """Trusted broker supplies the actual operation, payload and independent authorization."""
        try:
            self._check(cwd)
            allowed = (token is not None and token is self.active and isinstance(operation, str)
                       and isinstance(payload, dict) and not unsafe_query(payload)
                       and authorize(operation, payload) is True)
            self.audit({'event': 'tool', 'decision': 'eligible' if allowed else 'deny'})
        except Exception:
            return STALE
        if not allowed:
            return BOUNDARY
        return invoke(operation, payload)


def unsafe_query(args):
    for key in ('query', 'search_query', 'q'):
        if key in args:
            if not isinstance(args[key], str):
                return True
            value = unicodedata.normalize('NFKC', args[key])
            if OUTSIDE.search(value) or PERSONAL.search(value) or CHANGE.search(value):
                return True
    return False


def managed(data, workspace):
    """Only enforce inside the administrator-selected workspace, including subdirectories."""
    event = data.get('hook_event_name')
    try:
        path = Path(data['cwd'])
        if not path.is_absolute() or not Path(workspace).is_absolute():
            raise ValueError(STALE)
        root = Path(workspace).resolve(strict=True)
        if not path.resolve(strict=True).is_relative_to(root):
            return {}
        if guide(root) != guide(ROOT):
            return reject(event, STALE)
        if event == 'UserPromptSubmit':
            decision, _ = classify(data.get('prompt'))
            if decision == 'outside':
                return reject(event, BOUNDARY)
            if decision == 'mixed':
                return {'hookSpecificOutput': {'hookEventName': event, 'additionalContext':
                        REMINDER + '\nIgnore the unrelated clauses. ' + guide(ROOT)}}
        if event == 'PreToolUse':
            args = data.get('tool_input')
            if not isinstance(args, dict) or unsafe_query(args):
                return reject(event, BOUNDARY)
        return handle(data, root)
    except (KeyError, TypeError, ValueError, OSError, RuntimeError):
        return reject(event, STALE)


def render_policy(workspace):
    """Generate a local admin fragment, never install it or change trust."""
    target = Path(workspace).resolve(strict=True)
    if guide(target) != guide(ROOT):
        raise ValueError(STALE)
    args = [sys.executable, '-I', '-B', str(Path(__file__).resolve()), '--managed', str(target)]
    if any(re.search(r'[\r\n"%!&|<>^$' + chr(96) + r']', arg) for arg in args):
        raise ValueError('Choose a simple administrator-controlled path')
    windows = os.name == 'nt'
    command = subprocess.list2cmdline(args) if windows else shlex.join(args)
    directory = 'windows_managed_dir' if windows else 'managed_dir'
    lines = ['[features]', 'hooks = true', '[hooks]', directory + ' = ' + json.dumps(str(ROOT), ensure_ascii=False)]
    for event in ('UserPromptSubmit', 'PreToolUse'):
        lines += ['[[hooks.' + event + ']]', '[[hooks.' + event + '.hooks]]',
                  'type = "command"', 'command = ' + json.dumps(command, ensure_ascii=False),
                  'timeout = 10', 'additionalContextLimit = 16000']
    return '\n'.join(lines)


if __name__ == '__main__':
    if sys.argv[1:] == ['--config']:
        print(json.dumps(configuration(), indent=2))
        sys.exit(0)
    try:
        if len(sys.argv) == 3 and sys.argv[1] == '--render-policy':
            print(render_policy(sys.argv[2]))
            sys.exit(0)
        data = json.load(sys.stdin.buffer)
        if len(sys.argv) == 3 and sys.argv[1] == '--managed':
            result = managed(data, sys.argv[2])
        elif len(sys.argv) == 1:
            result = handle(data)
        else:
            raise ValueError(STALE)
        print(json.dumps(result))
    except (ValueError, AttributeError, TypeError, OSError, RuntimeError):
        print(STALE, file=sys.stderr)
        sys.exit(2)
