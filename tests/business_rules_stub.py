"""Synthetic confirmations for offline test construction only; never production evidence."""
import importlib.util
import json
from pathlib import Path
import re

spec = importlib.util.spec_from_file_location('business_rules_fixture', Path(__file__).resolve().parents[1] / 'core/business_rules.py')
rules = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rules)


def attach(workspace, manifest, standard=False):
    workspace = Path(workspace)
    state = json.loads((workspace / 'state.json').read_text(encoding='utf-8'))
    reqs = sorted(set(re.findall(r'^\|\s*(REQ-\d{3})\s*\|', (workspace / state['artifacts']['requirements']).read_text(encoding='utf-8'), re.M)))
    draft = {'businessRulesVersion': 'synthetic-1', 'openQuestions': [], 'delegatedRequirements': [],
             'rules': [{'id': 'BR-001', 'text': 'Synthetic rule covering fixture requirements; no real business approval.',
                        'requirementIds': reqs, 'origin': 'proposal', 'evidence': []}]}
    record, document = rules.prepare(workspace, state, manifest, draft, standard=standard)
    if standard:
        texts = {role: (workspace / row['path']).read_text(encoding='utf8') for role, row in record['sources'].items()}
        rules.business_documents(workspace, record, texts, Path.read_bytes, True)
    (workspace / 'business-rule-review.md').write_bytes(document.encode('utf-8'))
    response = 'Synthetic owner confirms synthetic-1 including BR-001. Test fixture only.'
    record['confirmation'] = {'status': 'confirmed', 'reviewer': 'Synthetic business owner', 'reviewerRole': 'business_owner',
                              'date': '2026-12-15', 'reviewedSnapshot': record['snapshotDigest'], 'acceptedProposalIds': ['BR-001']}
    envelope = rules.response_envelope(record, record['confirmation'], response)
    response_bytes = (json.dumps(envelope, indent=2) + '\n').encode()
    (workspace / 'business-rule-response.json').write_bytes(response_bytes)
    record['confirmation']['evidence'] = {'path': 'business-rule-response.json', 'sha256': rules.sha(response_bytes), 'quote': response}
    data = (json.dumps(record, indent=2) + '\n').encode()
    (workspace / 'business-rule-confirmation.json').write_bytes(data)
    manifest['businessRules'] = {'path': 'business-rule-confirmation.json', 'sha256': rules.sha(data)}
    # Synthetic evidence only for the isolated test workspace.
    context = rules.evaluation_context(record, workspace.resolve(), state, Path.read_bytes)
    evaluation = rules.evaluation_template(context, 'fixture author')
    evaluation.update(reviewer={'id': 'fixture reviewer', 'kind': 'human'}, reviewDate='2026-12-15')
    for key, row in evaluation['dimensions'].items():
        row.update(status='pass', severity='none', finding=key + ' synthetic result',
                   nextAction='Fixture only', requirementIds=reqs,
                   evidence=[dict(role=k, quote=(workspace / record['sources'][k]['path']).read_text(
                       encoding='utf-8-sig').strip()) for k in ['request', 'requirements']])
    (workspace / 'business-evaluation.json').write_text(json.dumps(evaluation), encoding='utf8')
    return record
