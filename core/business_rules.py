"""Offline final business-rule confirmation. No model, package or service calls."""
import argparse
from datetime import date
import hashlib
import json
import os
import tempfile
from pathlib import Path, PureWindowsPath
import re

POLICY = 'business-rule-confirmation-1.1'
STANDARD = 'business-rule-confirmation-1.2'


def documents():
    import importlib.util
    spec = importlib.util.spec_from_file_location('_hcm_documents', Path(__file__).with_name('document_standard.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def business_documents(workspace, record, texts, read, create=False):
    docs = documents()
    sources = {'requirements': texts['requirements'], 'workflow-spec': texts['specification']}
    return docs.sync(workspace, record, 'business', docs.packet(record, sources, 'business'), read, create)



RESPONSE_POLICY = 'business-rule-response-1.0'
REF = {'path', 'sha256'}
BASE = {'schemaVersion', 'policyVersion', 'authoringPath', 'case', 'versions', 'sources',
        'rules', 'delegatedRequirements', 'openQuestions', 'reviewDocument', 'snapshotDigest', 'confirmation'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip()) and value.strip().lower() not in {'tbd', 'todo', 'pending', 'unknown'}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def parse(data):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, 'Duplicate business-rule JSON key')
            result[key] = value
        return result
    result = json.loads(data.decode('utf-8-sig'), object_pairs_hook=unique)
    require(isinstance(result, dict), 'Business-rule record must be an object')
    return result


def local(workspace, value):
    require(isinstance(value, str) and value and '\\' not in value and ':' not in value,
            'Use a case-relative business-rule evidence path')
    p = Path(value)
    require(not p.is_absolute() and not PureWindowsPath(value).drive and '..' not in p.parts,
            'Business-rule path escapes its case')
    result = (workspace / p).resolve()
    require(result.is_relative_to(workspace), 'Business-rule evidence escapes its case')
    return result


def authoring_path(manifest):
    profile = manifest.get('artifactProfile')
    if profile == 'workflow':
        require('autonomous_outcomes' not in manifest.get('features', []), 'Outcome feature needs the application profile')
        return 'workflow'
    if profile == 'agentic_application':
        return 'fusion_claw' if 'autonomous_outcomes' in manifest.get('features', []) else 'agentic_application'
    return None


def source_paths(state, manifest):
    a = state['artifacts']
    result = {'request': a.get('request', 'request.md'), 'decisions': a.get('decisions', 'decisions.md'),
              'requirements': a['requirements'], 'specification': a['workflow-spec']}
    if 'spec-kit-review' in a:
        result['specKitReview'] = a['spec-kit-review']
    if manifest.get('artifactProfile') == 'agentic_application':
        result['experience'] = manifest['instructionContract']['experienceContract']['path']
    return result


def render(record):
    """Same human-visible rules/defaults are pinned, not a hidden parallel list."""
    if record['policyVersion'] == STANDARD:
        return documents().rules_page(record)
    v = record['versions']
    lines = ['# Final business rules - ' + v['businessRules'], '',
             'Path: ' + record['authoringPath'] + '. Requirements: ' + v['requirements'] +
             '; specification: ' + v['specification'] + '.', '',
             'Review the complete business behavior below before instruction generation. '
             'Correct any rule or proposal now. Silence and earlier individual answers are not this confirmation.', '']
    for rule in record['rules']:
        label = 'PROPOSAL - needs final acceptance' if rule['origin'] == 'proposal' else 'Recorded intake decision - included in this final review'
        lines += ['## ' + rule['id'] + ' - ' + label, '', rule['text'], '',
                  'Requirements: ' + ', '.join(rule['requirementIds']) + '.', '']
    lines += ['## Open business questions', '']
    lines += ['- ' + q for q in record['openQuestions']] or ['None.']
    lines += ['', '## Builder-owned work', '',
              'Technical discovery, supported bindings and validation remain with the assigned builder. '
              'You are confirming business behavior, not API, schema or implementation details.', '']
    if record['delegatedRequirements']:
        lines += ['Delegated requirement IDs: ' + ', '.join(sorted(r for d in record['delegatedRequirements'] for r in d['requirementIds'])) + '.', '']
    lines += ['## Confirmation boundary', '',
              'Confirm this named business-rule version, including every listed proposal, or request corrections. '
              'Confirmation permits instruction preparation only. Final instruction approval, builder discovery, '
              'artifact creation, employee-data access, testing, sends and publication remain separate.', '']
    return '\n'.join(lines)


def digest(record):
    return sha(json.dumps({k: record[k] for k in BASE - {'snapshotDigest', 'confirmation'}},
                          sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode('utf-8'))


def validate_spec_kit(record, texts, *, before_review=False):
    """Validate declared evidence only. This checkpoint never runs an extension."""
    if 'specKitReview' not in texts:
        require(not before_review, 'No Spec Kit decision record for this case')
        return  # Legacy dossier without the Stage 2 artifact role.
    review = parse(texts['specKitReview'].encode('utf-8'))
    require(set(review) == {'schemaVersion', 'case', 'requirementsVersion', 'offer', 'choice',
                            'response', 'outcome', 'reviewEvidence', 'continueResponse', 'findings'}
            and review['schemaVersion'] == '1.0', 'Invalid Spec Kit review record')
    require(text(record['versions']['requirements']) and review['case'] == record['case'] and
            review['requirementsVersion'] == record['versions']['requirements'],
            'Offer Spec Kit for the current case and requirements version')

    def quote(value):
        require(text(value) and value in texts['decisions'], 'Quote actual Spec Kit dialogue in decisions')

    quote(review['offer'])
    require(review['choice'] in ('declined', 'accepted'), 'Await explicit Spec Kit choice')
    quote(review['response'])
    require(review['response'] != review['offer'], 'Record a separate user response')
    findings = review['findings']
    require(isinstance(findings, list), 'Expected a list of review findings')
    outcome = review['outcome']
    if before_review:
        require(review['choice'] == 'accepted' and outcome == 'pending' and not findings
                and review['reviewEvidence'] is None and review['continueResponse'] is None,
                'Only explicit consent for an outstanding review permits the manual step')
        return
    if review['choice'] == 'declined':
        require(outcome == 'skipped' and not findings and review['reviewEvidence'] is None
                and review['continueResponse'] is None, 'Declined Spec Kit must stay skipped')
        return
    require(outcome in ('unavailable', 'completed'), 'Resolve the requested review first')
    quote(review['reviewEvidence'])
    if outcome == 'unavailable':
        require(not findings, 'Unavailable Spec Kit cannot have findings')
        quote(review['continueResponse'])
        require(review['continueResponse'] != review['response'], 'Record the fallback decision separately')
        return
    require(review['continueResponse'] is None, 'Unexpected fallback response')
    for item in findings:
        require(isinstance(item, dict) and set(item) == {'finding', 'decision', 'response', 'appliedText'}
                and item['decision'] in ('accepted', 'rejected'), 'Resolve each finding with the owner')
        quote(item['finding'])
        quote(item['response'])
        require(item['response'] != review['response'], 'Review consent cannot approve a finding')
        if item['decision'] == 'accepted':
            require(text(item['appliedText']) and item['appliedText'] in texts['requirements'],
                    'Trace the accepted change to the current requirement')
        else:
            require(item['appliedText'] is None, 'Rejected finding cannot claim a change')


def payload(record, state, manifest, texts):
    require(set(record) == BASE and record['schemaVersion'] == '1.0' and record['policyVersion'] in (POLICY, STANDARD),
            'Unknown business-rule confirmation contract')
    require(record['authoringPath'] == authoring_path(manifest), 'Business-rule path changed; review again')
    require(record['case'] == {k: state.get(k) for k in ('customerContext', 'useCase')} and
            all(text(v) for v in record['case'].values()), 'Business-rule confirmation belongs to another case')
    versions = record['versions']
    require(isinstance(versions, dict) and set(versions) == {'businessRules', 'requirements', 'specification'} and
            all(text(v) for v in versions.values()), 'Business-rule versions must be explicit')
    require(all(versions[k] == state['versions'][k] == manifest['versions'][k] for k in ('requirements', 'specification')),
            'Business-rule source versions changed; review again')
    require(set(record['sources']) == set(source_paths(state, manifest)), 'Missing canonical business-rule sources')
    validate_spec_kit(record, texts)
    ids = set(re.findall(r'^\|\s*(REQ-\d{3})\s*\|', texts['requirements'], re.M))
    require(ids, 'Business-rule review needs requirement IDs')
    require(isinstance(record['rules'], list) and record['rules'], 'Business-rule list is missing')
    seen, covered = set(), set()
    for rule in record['rules']:
        require(isinstance(rule, dict) and set(rule) == {'id', 'text', 'requirementIds', 'origin', 'evidence'}, 'Invalid business-rule row')
        require(isinstance(rule['id'], str) and re.fullmatch(r'BR-\d{3}', rule['id']) and rule['id'] not in seen,
                'Unique stable business-rule IDs required')
        seen.add(rule['id'])
        require(text(rule['text']) and not re.search(r'<(?:resolve|insert|replace|tbd)[^>]*>', rule['text'], re.I),
                'Business-rule text is unresolved')
        reqs = rule['requirementIds']
        require(isinstance(reqs, list) and reqs and len(set(reqs)) == len(reqs) and set(reqs) <= ids,
                'Business rule needs valid requirement mappings')
        covered.update(reqs)
        require(rule['origin'] in {'intake_decision', 'proposal'}, 'Label each business rule as intake decision or proposal')
        require(isinstance(rule['evidence'], list), 'Business-rule provenance must be a list')
        require(rule['origin'] == 'proposal' or bool(rule['evidence']), 'Intake decision needs original decision evidence')
        for ev in rule['evidence']:
            require(isinstance(ev, dict) and set(ev) == {'source', 'quote'} and ev['source'] in {'request', 'decisions'} and text(ev['quote']),
                    'Quote actual request/decision evidence, not generated instruction text')
            require(ev['quote'].replace('\r\n', '\n') in texts[ev['source']].replace('\r\n', '\n'), 'Business-rule source quote not found')
    delegated = record['delegatedRequirements']
    require(isinstance(delegated, list), 'Delegated requirement list required')
    technical = set()
    for row in delegated:
        require(isinstance(row, dict) and set(row) == {'requirementIds', 'owner', 'reason', 'stopRule'}, 'Invalid builder delegation')
        values = row['requirementIds']
        require(isinstance(values, list) and values and len(set(values)) == len(values) and set(values) <= ids and not technical.intersection(values),
                'Unknown/duplicate delegated requirements')
        require(row['owner'] == manifest.get('builderRoute') and text(row['reason']) and row['stopRule'] == 'verify_before_use',
                'Technical-only delegation needs owning builder and verify-before-use stop')
        technical.update(values)
    require(not (covered & technical) and covered | technical == ids,
            'Every requirement needs business-rule coverage or explicit technical delegation, never both')
    require(isinstance(record['openQuestions'], list) and all(text(q) for q in record['openQuestions']), 'Invalid open business questions')


def prepare(workspace, state, manifest, draft, review='business-rule-review.md', reader=None, *, standard=True):
    """Return a pending record and deterministic review; does not grant approval."""
    workspace = Path(workspace).resolve()
    require(authoring_path(manifest) is not None, 'Checkpoint currently covers Workflow, Agentic App and Fusion Claw only')
    require(isinstance(draft, dict) and set(draft) == {'businessRulesVersion', 'rules', 'delegatedRequirements', 'openQuestions'}, 'Invalid business-rule draft fields')
    paths = source_paths(state, manifest)
    read = reader or (lambda p: p.read_bytes())
    sources, texts = {}, {}
    for role, path in paths.items():
        data = read(local(workspace, path))
        sources[role] = {'path': path, 'sha256': sha(data)}
        texts[role] = data.decode('utf-8-sig')
    record = {'schemaVersion': '1.0', 'policyVersion': STANDARD if standard else POLICY, 'authoringPath': authoring_path(manifest),
              'case': {k: state.get(k) for k in ('customerContext', 'useCase')},
              'versions': {**{k: state['versions'][k] for k in ('requirements', 'specification')}, 'businessRules': draft['businessRulesVersion']},
              'sources': sources, **{k: draft[k] for k in ('rules', 'delegatedRequirements', 'openQuestions')},
              'reviewDocument': {'path': review, 'sha256': ''}, 'snapshotDigest': '', 'confirmation': {'status': 'pending'}}
    local(workspace, review)
    require(review not in paths.values(), 'Review document must not overwrite a source')
    payload(record, state, manifest, texts)
    document = render(record)
    record['reviewDocument']['sha256'] = sha(document.encode('utf-8'))
    record['snapshotDigest'] = digest(record)
    return record, document


def response_envelope(record, confirmation, response):
    """Bind recorded user wording to its review context; does not authenticate/approve it."""
    require(confirmation.get('status') in {'confirmed', 'changes_requested'}, 'Response needs an explicit decision')
    require(isinstance(response, str) and bool(response.strip()), 'Preserve the actual nonempty user response')
    context = {'schemaVersion': '1.0', 'policyVersion': RESPONSE_POLICY, 'case': record['case'],
               'authoringPath': record['authoringPath'], 'versions': record['versions'],
               **{k: confirmation[k] for k in ('status', 'reviewer', 'reviewerRole', 'date', 'reviewedSnapshot')},
               'response': response}
    if confirmation['status'] == 'confirmed':
        context['acceptedProposalIds'] = confirmation['acceptedProposalIds']
    return context


def atomic_register(snapshot, manifest_path, data):
    """Publish a complete manifest after checking all observed inputs for edits."""
    fd, name = tempfile.mkstemp(prefix='.business-rules-', suffix='.tmp', dir=manifest_path.parent)
    staged = Path(name)
    try:
        with os.fdopen(fd, 'wb') as stream:
            if stream.write(data) != len(data):
                raise OSError('Short manifest write; original registration preserved')
            stream.flush()
            os.fsync(stream.fileno())
        snapshot.assert_current()
        os.replace(staged, manifest_path)
    finally:
        staged.unlink(missing_ok=True)


def assess(workspace, state, manifest, reader=None):
    workspace = Path(workspace).resolve(strict=True)
    read = reader or (lambda p: p.read_bytes())
    if authoring_path(manifest) is None:
        require('businessRules' not in manifest, 'Checkpoint is not enabled for this future profile')
        return {'status': 'not_applicable', 'confirmed': True}
    registered = manifest.get('businessRules')
    require(isinstance(registered, dict) and set(registered) == REF,
            'Final business-rule confirmation missing; explicit migration/review required, never copied from instruction approval')
    identities = set()
    def pin(item):
        require(isinstance(item, dict) and set(item) == REF, 'Invalid business-rule fingerprint')
        p = local(workspace, item['path'])
        require(p.is_file(), 'Missing business-rule evidence')
        stat = p.stat(); identity = (stat.st_dev, stat.st_ino) if stat.st_ino else str(p)
        require(identity not in identities, 'Business-rule evidence roles must be distinct files')
        identities.add(identity)
        data = read(p)
        require(sha(data) == item['sha256'], 'Stale business-rule evidence; renew review rather than refreshing approval')
        return data
    record = parse(pin(registered))
    require(isinstance(record.get('sources'), dict), 'Business-rule source map missing')
    paths = source_paths(state, manifest)
    require(set(record['sources']) == set(paths), 'Business-rule source roles changed')
    texts = {}
    for role, path in paths.items():
        require(record['sources'][role].get('path') == path, 'Business-rule source role reassigned')
        texts[role] = pin(record['sources'][role]).decode('utf-8-sig')
    payload(record, state, manifest, texts)
    document = pin(record['reviewDocument']).decode('utf-8')
    require(document == render(record), 'Displayed business-rule review differs from confirmed rules')
    require(record['snapshotDigest'] == digest(record), 'Business-rule snapshot digest changed')
    confirm = record['confirmation']
    require(isinstance(confirm, dict) and confirm.get('status') in {'pending', 'confirmed', 'changes_requested'}, 'Invalid business-rule confirmation status')
    if confirm['status'] == 'pending':
        require(set(confirm) == {'status'}, 'Pending business-rule review cannot claim approval evidence')
    else:
        fields = {'status', 'reviewer', 'reviewerRole', 'date', 'reviewedSnapshot', 'evidence'}
        if confirm['status'] == 'confirmed': fields.add('acceptedProposalIds')
        require(set(confirm) == fields, 'Exact business-rule confirmation evidence required')
        require(text(confirm['reviewer']) and confirm['reviewerRole'] == 'business_owner', 'Business-owner confirmation required')
        date.fromisoformat(confirm['date'])
        require(confirm['reviewedSnapshot'] == record['snapshotDigest'], 'Confirmation refers to an older business-rule review')
        ev = confirm['evidence']
        require(isinstance(ev, dict) and set(ev) == {'path', 'sha256', 'quote'} and text(ev['quote']), 'Explicit user-response evidence required')
        envelope = parse(pin({k: ev[k] for k in REF}))
        require(envelope == response_envelope(record, confirm, envelope.get('response')),
                'User response belongs to a different review snapshot, case, path, version or decision')
        require(ev['quote'].replace('\r\n', '\n') in envelope['response'].replace('\r\n', '\n'),
                'User-response quote not found in actual response text')
        if confirm['status'] == 'confirmed':
            proposals = {r['id'] for r in record['rules'] if r['origin'] == 'proposal'}
            accepted = confirm['acceptedProposalIds']
            require(isinstance(accepted, list) and len(accepted) == len(set(accepted)) and set(accepted) == proposals,
                    'Every displayed proposal needs explicit final acceptance')
            require(not record['openQuestions'], 'Resolve open business questions before confirmation')
    if record['policyVersion'] == STANDARD:
        business_documents(workspace, record, texts, read)
    ok = confirm['status'] == 'confirmed'
    return {'policyVersion': record['policyVersion'], 'status': confirm['status'], 'confirmed': ok, 'authoringPath': record['authoringPath'],
            'businessRulesVersion': record['versions']['businessRules'], 'snapshotDigest': record['snapshotDigest'],
            'rules': len(record['rules']), 'proposals': sum(r['origin'] == 'proposal' for r in record['rules']),
            'limit': 'Checks source/visible-review/response hashes and declared confirmation; not semantic completeness, authenticated identity or filesystem write prevention. Grants no instruction/build/operation approval.'}


def reserve_review(workspace, version, texts, snapshot):
    """Record one start per version without running a command or granting business authority."""
    import runpy
    runpy.run_path(str(Path(__file__).resolve().parent / "turn_guard.py"))["verify_entry"]()
    review = parse(texts['specKitReview'].encode('utf-8'))
    key = sha(version.encode('utf-8'))
    receipt = workspace / ('spec-kit-start-' + key + '.json')
    snapshot.assert_current()
    try:
        with receipt.open('x', encoding='utf8') as out:
            json.dump({'case': review['case'], 'requirementsVersion': version,
                       'decisionDigest': sha(texts['specKitReview'].encode('utf-8'))}, out)
    except FileExistsError as exc:
        raise ValueError('Review already reserved for this version. Do not repeat it.') from exc
    snapshot.assert_current()


def practice_assessment(record, decisions):
    """Describe observable work, never infer that an upstream skill ran."""
    rules = record['rules']
    citations = {r['id']: sorted({e['source'] for e in r['evidence']})
                 for r in rules if r['origin'] == 'intake_decision'}
    mapping = {r['id']: r['requirementIds'] for r in rules}
    rows = {}

    def add(name, status, reason, evidence):
        rows[name] = dict(status=status, reason=reason, evidence=evidence)

    for name in ('grill-me', 'grilling', 'domain-modeling'):
        add(name, 'unverified', 'Rule text alone cannot establish the interview or modeling method.', [])
    add('grill-with-docs', 'evidenced' if citations else 'unverified',
        'Recorded intake decisions with source quotations.' if citations else 'No quoted intake decisions.',
        list(citations))
    add('to-spec', 'evidenced' if mapping else 'unverified',
        'Rule to requirement mappings in the formal review.', list(mapping))
    add('to-questionnaire', 'unverified' if record['openQuestions'] else 'not_needed_at_checkpoint',
        'Open questions require owner input.' if record['openQuestions'] else
        'No unresolved business questions at this checkpoint. Earlier questionnaires are unknown.', [])
    add('writing-for-agents', 'evidenced', 'Generated review separates builder work and confirmation.',
        ['reviewDocument'])
    # Optional coordinator notes reference line numbers only. Never copy interview text.
    for i, line in enumerate(decisions.splitlines(), 1):
        match = re.fullmatch(r'Practice ([a-z-]+) (applied|not_needed) - (\S.*)', line)
        if match and match[1] in rows:
            ref = 'decisions:' + str(i)
            row = rows[match[1]]
            row.setdefault('notes', []).append(dict(declared=match[2], reference=ref))
    return dict(schemaVersion='1.0', case=record['case'], versions=record['versions'],
                snapshotDigest=record['snapshotDigest'], sources=record['sources'],
                reviewDocument=record['reviewDocument'], decisionSources=citations,
                requirementMap=mapping, practices=rows, grantsApproval=False)


# This is an evidence validator. Judgments belong to a separate reviewer.
EVALUATION = 'business-evaluation-1.0'
DIMENSIONS = dict(enumerate((
    'Intent and scope', 'Population and eligibility', 'Decision consistency',
    'Effective dates', 'Data accuracy and calculations', 'Security and privacy',
    'Exceptions and recovery', 'Output usability', 'Acceptance examples',
    'Omissions, assumptions and contradictions'), 1))


def evaluation_context(record, workspace, state, read):
    # Include examples and setup evidence outside the confirmed business snapshot.
    extra = {}
    for role, name in [('acceptance', state['artifacts'].get('acceptance-tests')),
                       ('setup', state['artifacts'].get('fscr-intake', 'fscr-intake.json'))]:
        if name and local(workspace, name).is_file():
            extra[role] = sha(read(local(workspace, name)))
    return dict(policy=EVALUATION, snapshotDigest=record['snapshotDigest'],
                authoringPath=record['authoringPath'], inputs=extra)


def evaluation_template(context, author):
    require(text(author), 'Identify the actual business requirements author')
    return dict(context=context, author=author, reviewer={'id': '', 'kind': ''},
                reviewDate='', dimensions={
                    'B'+str(i): dict(status='unassessed', severity='', finding='', nextAction='',
                                    requirementIds=[], evidence=[]) for i in DIMENSIONS})


def evaluate(review, context, texts):
    require(review.get('context') == context, 'Stale independent business evaluation. Reassess changed inputs.')
    reviewer = review['reviewer']
    require(text(review['author']) and text(reviewer['id']) and
            reviewer['kind'] in ('human', 'independent_ai') and
            ' '.join(review['author'].casefold().split()) != ' '.join(reviewer['id'].casefold().split()),
            'A separate business reviewer is required')
    date.fromisoformat(review['reviewDate'])
    rows = review['dimensions']
    require(isinstance(rows, dict) and set(rows) == {'B'+str(i) for i in DIMENSIONS},
            'Business evaluation requires B1 through B10')
    ids = set(re.findall(r'^\|\s*(REQ-\d{3})\s*\|', texts['requirements'], re.M))
    covered, blockers = set(), []
    for key, row in rows.items():
        require(isinstance(row, dict) and set(row) == {
            'status', 'severity', 'finding', 'nextAction', 'requirementIds', 'evidence'},
            key + ' requires an explicit judgment')
        require(text(row['finding']) and text(row['nextAction']), key + ' missing finding or action')
        links = row['requirementIds']
        require(isinstance(links, list) and links and set(links) <= ids, key + ' invalid requirement mapping')
        covered.update(links)
        roles = set()
        require(isinstance(row['evidence'], list), key + ' missing evidence')
        for citation in row['evidence']:
            role, quote = citation['role'], citation['quote']
            require(role in texts and text(quote) and
                    quote.replace('\r\n', '\n') in texts[role].replace('\r\n', '\n'),
                    key + ' quotation does not match the source')
            roles.add(role)
        require(roles & {'request', 'decisions'} and roles & {'requirements', 'specification'},
                key + ' compare intake with the written requirements')
        if (row['status'], row['severity']) != ('pass', 'none'):
            blockers.append(key)
    require(ids and covered == ids, 'Independent review must cover every requirement')
    require(not blockers, 'Resolve business findings and reassess ' + ', '.join(blockers))
    return dict(policy=EVALUATION, reviewer=reviewer, dimensions=len(rows),
                requirements=len(ids), status='pass', context=context,
                limit='Validates recorded evidence. Reviewer identity and semantic accuracy require human or agent oversight.')


def business_evaluation(workspace, record, state, read):
    path = local(workspace, 'business-evaluation.json')
    require(path.is_file(), 'Missing independent business evaluation. Review B1 through B10 before approval.')
    texts = {role: read(local(workspace, ref['path'])).decode('utf-8-sig')
             for role, ref in record['sources'].items()}
    data = read(path)
    result = evaluate(parse(data), evaluation_context(record, workspace, state, read), texts)
    result['sha256'] = sha(data)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=['prepare', 'check', 'review-choice', 'review-start',
                                              'evaluation-template', 'evaluate'])
    parser.add_argument('--author')
    parser.add_argument('--workspace', required=True, type=Path)
    parser.add_argument('--draft', type=Path)
    parser.add_argument('--record', default='business-rule-confirmation.json')
    parser.add_argument('--review', default='business-rule-review.md')
    args = parser.parse_args()
    try:
        workspace = args.workspace.resolve(strict=True)
        import readiness
        snapshot = readiness.Snapshot(workspace)
        state = parse(snapshot.read(workspace / 'state.json'))
        manifest_path = local(workspace, state['artifacts']['readiness'])
        manifest = parse(snapshot.read(manifest_path))
        if args.operation in ('evaluation-template', 'evaluate'):
            readiness.scope_module().check_case(workspace, manifest, snapshot)
            assess(workspace, state, manifest, snapshot.read)
            record = snapshot.object(local(workspace, manifest['businessRules']['path']))
            if args.operation == 'evaluate':
                output = business_evaluation(workspace, record, state, snapshot.read)
            else:
                output = evaluation_template(evaluation_context(record, workspace, state, snapshot.read), args.author)
            snapshot.assert_current()
            print(json.dumps(output, indent=2))
            return 0
        if args.operation in ('review-choice', 'review-start'):
            readiness.scope_module().check_case(workspace, manifest, snapshot)
            version = state['versions']['requirements']
            require(text(version) and version == manifest['versions']['requirements'], 'Set current requirements version')
            paths = source_paths(state, manifest)
            texts = {k: snapshot.read(local(workspace, v)).decode('utf-8-sig')
                     for k, v in paths.items() if k in ('decisions', 'specKitReview')}
            validate_spec_kit({'case': {k: state[k] for k in ('customerContext', 'useCase')},
                               'versions': {'requirements': version}}, texts, before_review=True)
            snapshot.assert_current()
            status = 'choice_recorded'
            if args.operation == 'review-start':
                # A fresh, explicit owner decision is required even after a successful health check.
                import importlib.util
                script = Path(__file__).resolve().parents[1] / 'integrations/spec-kit/bootstrap.py'
                spec = importlib.util.spec_from_file_location('hcm_registration', script)
                registration = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(registration)
                require(registration.verify() == 'ready', 'Review unavailable. Offer standard authoring.')
                reserve_review(workspace, version, texts, snapshot)
                status = 'review_reserved'
            print(json.dumps({'status': status, 'invoked': False, 'grantsApproval': False}))
            return 0
        if args.operation == 'prepare':
            readiness.scope_module().check_case(workspace, manifest, snapshot)
            require(args.draft is not None, 'Supply the coordinator-authored business-rule draft')
            record, review = prepare(workspace, state, manifest, parse(snapshot.read(local(workspace, str(args.draft)))), args.review, snapshot.read, standard=True)
            target = local(workspace, args.record); review_path = local(workspace, args.review)
            require(target != review_path and target != manifest_path and review_path != manifest_path, 'Distinct output/manifest paths required')
            report = target.with_name(target.stem + '.practices.json')
            require(report not in (target, review_path, manifest_path) and not report.exists(),
                    'Preserve existing practice evidence and choose a new record path')
            require(not target.exists() and not review_path.exists(), 'Preserve prior reviews; choose new record/review paths')
            decisions = snapshot.read(local(workspace, record['sources']['decisions']['path'])).decode('utf-8-sig')
            assessment = practice_assessment(record, decisions)
            source_text = {role: snapshot.read(local(workspace, x['path'])).decode('utf-8-sig')
                           for role, x in record['sources'].items()}
            directory = business_documents(workspace, record, source_text, snapshot.read, True)
            with review_path.open('x', encoding='utf-8', newline='') as f: f.write(review)
            data = (json.dumps(record, indent=2, ensure_ascii=False) + '\n').encode('utf-8')
            with target.open('xb') as f: f.write(data)
            with report.open('x', encoding='utf-8', newline='') as f:
                f.write(json.dumps(assessment, indent=2, ensure_ascii=False) + '\n')
            manifest['businessRules'] = {'path': args.record, 'sha256': sha(data)}
            atomic_register(snapshot, manifest_path, (json.dumps(manifest, indent=2, ensure_ascii=False) + '\n').encode('utf-8'))
            print(json.dumps({'status': 'pending', 'review': args.review, 'record': args.record, 'practiceAssessment': report.name, 'documents': directory, 'grantsApproval': False}))
        else:
            # Reuse the hardened snapshot/scope route for check-only operation.
            import readiness
            result = readiness.assess(workspace, 'business_rules')
            print(json.dumps(result, indent=2))
            return 0 if result['ready'] else 2
        return 0
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(json.dumps({'status': 'blocked', 'reason': str(exc), 'grantsApproval': False}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
