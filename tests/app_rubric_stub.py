"""Explicitly synthetic assessments for component controls; never semantic evidence."""
import json
from core import app_rubric as rubric


def attach(workspace, manifest, value, stage='instruction'):
    contract = manifest['instructionContract'] if stage == 'instruction' else manifest['buildContract']
    sources = [{'path': p, 'sha256': rubric.sha((workspace / p).read_bytes())}
               for p in ('request.md', 'decisions.md', 'fscr-intake.json')]
    sources.append(manifest['instructionContract']['experienceContract'])
    if stage == 'build':
        sources += manifest['instructionContract']['subjects']
    record = rubric.prepare(workspace, stage, contract['subjects'], manifest['versions'], sources, 'synthetic-author')
    instruction = manifest['instructionContract']['subjectRoles']['build-prompt'] if stage == 'instruction' else contract['plan']
    quotes = [{'path': instruction, 'quote': (workspace / instruction).read_text(encoding='utf-8')},
              {'path': 'request.md', 'quote': (workspace / 'request.md').read_text(encoding='utf-8')}]
    writes = any(a.get('effect') != 'read_only' for a in value.get('actions', []))
    policy, _ = rubric.definition(lambda p: p.read_bytes())
    for key, row in record['dimensions'].items():
        row.update(score=2, requirementIds=['REQ-001'])
        for cid, finding in row['criteria'].items():
            applicable = policy['dimensions'][key]['criteria'][cid]['appliesWhen'] == 'always' or writes
            finding.update(status='pass' if applicable else 'not_applicable', evidence=quotes,
                           finding='Synthetic control fixture declaration, not real review or capability proof.')
    for finding in record['gates'].values():
        finding.update(status='pass', evidence=quotes, finding='Synthetic fixture gate assertion.')
    if stage == 'build':
        record['bindings'] = [{'id': 'view:' + v['id'], 'effect': 'read_only', 'kind': 'native',
                               'status': 'verified', 'target': 'Synthetic native view', 'evidence': quotes}
                              for v in value['views']]
        record['bindings'] += [{'id': 'action:' + a['id'], 'effect': a['effect'], 'kind': 'operation',
                                'status': 'verified', 'target': 'Synthetic supported operation', 'evidence': quotes}
                               for a in value['actions']]
    record.update(reviewer={'id': 'synthetic-evaluator', 'kind': 'coordinator'}, reviewDate='2026-11-25')
    record['subjectDigest'] = rubric.digest(record)
    filename = 'app-' + stage + '-rubric.json'
    data = (json.dumps(record, indent=2) + '\n').encode('utf-8')
    (workspace / filename).write_bytes(data)
    contract['appRubric'] = {'path': filename, 'sha256': rubric.sha(data)}
    return record
