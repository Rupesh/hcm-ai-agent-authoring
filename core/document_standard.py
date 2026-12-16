"""Deterministic private review documents. No service access or approvals."""
import hashlib
import json
from pathlib import Path
import re

PATHS = {'workflow': 'Workflow', 'agentic_application': 'Agentic App', 'fusion_claw': 'Fusion Claw'}
ROLES = {'requirements': 'Requirements', 'workflow-spec': 'Specification',
         'business-review': 'Functional review', 'acceptance-tests': 'Acceptance tests',
         'builder-obligations': 'Builder responsibilities', 'build-prompt': 'Detailed instruction'}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def clean(value):
    require(isinstance(value, str) and value.strip() and len(value.splitlines()) == 1
            and '\n' not in value and '\r' not in value, 'Single-line document metadata required')
    return value.replace('|', r'\|')


def requirement_ids(text):
    rows = re.findall(r'^\|[ \t]*([^|\r\n]+)\|', text, re.M)
    ids = [x.strip() for x in rows if re.match(r'REQ[-_ ]', x.strip(), re.I)]
    require(ids and len(ids) == len(set(ids)) and all(re.fullmatch(r'REQ-[0-9]{3}', x) for x in ids),
            'Use distinct REQ-001 style requirement table identifiers')
    return set(ids)


def coverage(text, ids):
    tests = {}
    for line in text.splitlines():
        match = re.match(r'^(?:#{2,6}\s+|\|\s*)(AT[-_ ]\S+)(.*)', line, re.I)
        if not match:
            continue
        key, tail = match.groups()
        require(re.fullmatch(r'AT-[0-9]{3}[a-z]?', key) and key not in tests,
                'Invalid or duplicate acceptance ID ' + key)
        links = set(re.findall(r'\bREQ-[0-9]{3}\b', tail))
        require(links and links <= ids, 'Missing or unknown requirement for ' + key)
        tests[key] = links
    require(set().union(*tests.values()) == ids, 'Map every requirement to an AT-001 heading or row')
    return tests


def page(record, title, status, sections):
    v = record['versions']
    lines = ['# ' + title, '', '## Document details', '',
             '- Case — ' + clean(record['case']['useCase']),
             '- Type — ' + PATHS[record['authoringPath']],
             '- Requirements — ' + clean(v['requirements']),
             '- Specification — ' + clean(v['specification']),
             '- Business rules — ' + clean(v['businessRules']),
             '- Status — ' + status, '']
    for heading, body in sections:
        require(body.strip(), 'Empty document section ' + heading)
        lines.extend(['## ' + heading, '', body.strip(), ''])
    return '\n'.join(lines)


def rules_page(record):
    rows = []
    for rule in record['rules']:
        require(re.fullmatch(r'BR-[0-9]{3}', rule['id']), 'Use BR-001 style rule identifiers')
        label = 'Proposal' if rule['origin'] == 'proposal' else 'Recorded decision'
        rows.append('### ' + rule['id'] + ' · ' + label + '\n\n' + clean(rule['text'])
                    + '\n\nRequirements — ' + ', '.join(rule['requirementIds']))
    delegated = ['- ' + ', '.join(x['requirementIds']) + ' · ' + clean(x['owner']) + ' · '
                 + clean(x['reason']) + ' · Verify before use.' for x in record['delegatedRequirements']]
    return page(record, 'Business rules', 'For business review', [
        ('Rules and proposals', '\n\n'.join(rows) or 'No business rules.'),
        ('Open business questions', '\n'.join('- ' + clean(q) for q in record['openQuestions']) or 'None.'),
        ('Builder responsibilities', '\n'.join(delegated) or 'Verify technical capabilities and bindings before use.'),
        ('Decision requested', 'Confirm this business rule version including all proposals, or request corrections. '
         'Instruction approval, building, live access and publication require separate decisions.')])


def section_body(text):
    # Keep source wording and nested examples. The outer heading belongs to the standard.
    lines = text.strip().splitlines()
    if len(lines) > 1 and lines[0].startswith('# '):
        lines.pop(0)
    if lines and re.fullmatch(r'## Detailed workflow instruction (?:v[0-9.]+ · Working draft for owner review|[|] Review draft [0-9.]+|v[0-9.]+)', lines[0]):
        lines.pop(0)
    return '\n'.join(re.sub(r'^(#{1,2})[ \t]+', '### ', x) for x in lines)


def packet(record, texts, stage, approval=None):
    ids = requirement_ids(texts['requirements'])
    tests = coverage(texts['acceptance-tests'], ids) if stage != 'business' else {}
    links = {key: [] for key in ids}
    for rule in record['rules']:
        for key in rule['requirementIds']:
            links[key].append(rule['id'])
    status = {'business': 'For business review', 'instruction': 'For instruction review',
              'approved': 'Approved instruction'}[stage]
    if stage == 'approved':
        require(approval and approval['status'] == 'approved', 'Instruction approval required')
        status += ' · ' + clean(approval['reviewer']) + ' · ' + clean(approval['date'])
    matrix = ['| Requirement | Business rules | Acceptance tests |', '|---|---|---|']
    for key in sorted(ids):
        cases = ', '.join(sorted(k for k, v in tests.items() if key in v))
        matrix.append('| ' + key + ' | ' + (', '.join(links[key]) or 'Builder-owned') +
                      ' | ' + (cases or 'At instruction review') + ' |')
    files = {}
    if stage == 'business':
        files['business-rules.md'] = rules_page(record)
    for role, title in ROLES.items():
        if stage == 'business' and role not in ('requirements', 'workflow-spec'):
            continue
        files[role + '.md'] = page(record, title, status, [('Content', section_body(texts[role])),
            ('Review scope', 'See the document index for coverage and approval scope.')])
    if stage != 'business':
        cf = record['confirmation']
        require(cf['status'] == 'confirmed', 'Business confirmation required')
        files['business-rules.md'] = rules_page(record).replace(
            '- Status — For business review\n', '- Status — Confirmed · ' + clean(cf['reviewer'])
            + ' · ' + clean(cf['date']) + '\n', 1).split('\n## Decision requested\n')[0]
    scope = {'business': 'Confirm the rules and proposals before instruction preparation.',
             'instruction': 'Business rules confirmed. Review the detailed instruction and planned tests.',
             'approved': 'Instruction approval covers handoff only. Runtime tests and deployment are separate.'}
    files['index.md'] = page(record, 'Document index', status, [
        ('Documents', '\n'.join('- [' + v.splitlines()[0][2:] + '](' + k + ')' for k, v in files.items())),
        ('Traceability', '\n'.join(matrix)), ('Approval scope', scope[stage])])
    data = {k: v.encode('utf-8') for k, v in files.items()}
    metadata = dict(standard='hcm-documents-1.0', stage=stage, case=record['case'],
                    versions=record['versions'], snapshot=record['snapshotDigest'],
                    files={k: hashlib.sha256(v).hexdigest() for k, v in data.items()})
    data['manifest.json'] = (json.dumps(metadata, indent=2, sort_keys=True) + '\n').encode()
    return data


def sync(workspace, record, stage, data, read, create=False):
    root = Path(workspace).resolve()
    folder = root
    digest = record['snapshotDigest']
    require(re.fullmatch('[a-f0-9]{64}', digest) and stage in ('business', 'instruction', 'approved'),
            'Invalid document destination')
    for part in ('documents', digest[:16], stage):
        folder = folder / part
        require(not folder.is_symlink() and folder.resolve() == folder, 'Linked document directory')
        if create:
            folder.mkdir(exist_ok=True)
    for name, expected in data.items():
        path = folder / name
        require(path.parent == folder and not path.is_symlink(), 'Invalid document path')
        if create and not path.exists():
            with path.open('xb') as f:
                f.write(expected)
        require(path.is_file() and read(path) == expected, 'Missing or changed standard document ' + name)
    require({x.name for x in folder.iterdir()} == set(data), 'Unexpected file in document set')
    return folder.relative_to(root).as_posix()


def instruction(workspace, state, manifest, record, read, stage='instruction', create=False):
    root = Path(workspace).resolve()
    texts = {}
    for role in ROLES:
        path = (root / state['artifacts'][role]).resolve()
        require(path.is_relative_to(root) and path.is_file(), 'Missing case document ' + role)
        texts[role] = read(path).decode('utf-8-sig')
    return sync(root, record, stage, packet(record, texts, stage, manifest.get('review')), read, create)
