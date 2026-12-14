"""Offline App rubric evidence validation. No semantic judging or native execution."""
import argparse
from datetime import date
import importlib.util
import json
import math
from pathlib import Path
import re


def module(name):
    spec = importlib.util.spec_from_file_location('_app_' + name, Path(__file__).with_name(name + '.py'))
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


common = module('workflow_rubric')
require, text, sha, parse, local = common.require, common.text, common.sha, common.parse, common.local
POLICY = 'agentic-app-rubric-1.1'
DEFINITION = Path(__file__).with_name('app-rubric.json')
WEIGHTS = dict(zip(('D' + str(i) for i in range(1, 11)), (3, 3, 3, 3, 2, 2, 2, 2, 3, 2)))
GATES = {'placeholders', 'grounding', 'confirmation', 'coverage', 'authorization', 'consistency', 'platform_safety', 'fscr_choice'}
STATES = {'pass', 'partial', 'fail', 'blocked', 'unassessed', 'not_applicable'}


def definition(read):
    data = read(DEFINITION)
    value = parse(data)
    require(value['policyVersion'] == POLICY and value['weightedMaximum'] == 50, 'Unknown App rubric policy')
    require({k: v['weight'] for k, v in value['dimensions'].items()} == WEIGHTS, 'App rubric weights changed')
    require(set(value['hardGates']) == GATES, 'App hard gates changed')
    criteria = {cid for d in value['dimensions'].values() for cid in d['criteria']}
    stops = value.get('hardStopCriteria')
    require(isinstance(stops, list) and bool(stops) and len(set(stops)) == len(stops) and set(stops) <= criteria,
            'Explicit valid App mandatory-criterion stops required')
    bands = value.get('ratingBands')
    require(isinstance(bands, dict) and set(bands) == {'passPercent', 'borderlinePercent'} and
            all(type(v) in {int, float} and math.isfinite(v) for v in bands.values()) and
            0 <= bands['borderlinePercent'] < bands['passPercent'] <= 100, 'Invalid App policy rating bands')
    return value, sha(data)


def digest(record):
    """Review claims are not inputs; exact subjects, sources and stage are."""
    keys = ('schemaVersion', 'policyVersion', 'rubricSha256', 'stage', 'versions', 'subjects', 'sources', 'sourceRoles', 'authorId')
    payload = {k: record[k] for k in keys}
    for key in ('subjects', 'sources'):
        payload[key] = sorted(payload[key], key=lambda r: r['path'])
    return sha(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode('utf-8'))


def prepare(workspace, stage, subjects, versions, sources, author):
    policy, fingerprint = definition(lambda p: p.read_bytes())
    state = parse((Path(workspace) / 'state.json').read_bytes())
    manifest = parse(local(Path(workspace).resolve(), state['artifacts']['readiness']).read_bytes())
    source_roles = {r['path']: 'reference' for r in sources}
    declared = {state['artifacts'].get('request', 'request.md'): 'request',
                state['artifacts'].get('decisions', 'decisions.md'): 'decision',
                'fscr-intake.json': 'fscr_intake', manifest['instructionContract']['experienceContract']['path']: 'experience'}
    if stage == 'build':
        declared.update({r['path']: 'instruction' for r in manifest['instructionContract']['subjects']})
    source_roles.update({p: role for p, role in declared.items() if p in source_roles})
    def finding():
        return {'status': 'unassessed', 'finding': 'Not evaluated.', 'owner': 'review owner',
                'nextAction': 'Review actual evidence.', 'evidence': []}
    return {'schemaVersion': '1.0', 'policyVersion': POLICY, 'rubricSha256': fingerprint,
            'stage': stage, 'versions': versions, 'subjects': subjects, 'sources': sources, 'authorId': author,
            'sourceRoles': source_roles,
            'reviewer': None, 'reviewDate': None, 'subjectDigest': None, 'previousReview': None,
            'dimensions': {key: {'score': None, 'requirementIds': [], 'criteria': {cid: finding() for cid in row['criteria']}}
                           for key, row in policy['dimensions'].items()},
            'gates': {key: finding() for key in policy['hardGates']}, 'findings': [], 'bindings': []}


def assess(workspace, record, *, subjects, versions, stage, experience, reader=None):
    workspace = Path(workspace).resolve(strict=True)
    read = reader or (lambda p: p.read_bytes())
    policy, fingerprint = definition(read)
    require(set(record) == {'schemaVersion', 'policyVersion', 'rubricSha256', 'stage', 'versions', 'subjects', 'sources',
                            'authorId', 'reviewer', 'reviewDate', 'subjectDigest', 'previousReview', 'dimensions',
                            'gates', 'findings', 'bindings', 'sourceRoles'}, 'Invalid App assessment fields')
    require(record['schemaVersion'] == '1.0' and record['policyVersion'] == POLICY and record['rubricSha256'] == fingerprint,
            'App rubric policy changed; reassess')
    require(stage in {'instruction', 'build'} and record['stage'] == stage, 'App instruction/build assessments are separate')
    require(record['versions'] == versions and record['subjects'] == subjects and bool(subjects), 'Stale App assessment subjects/versions')
    require(text(record['authorId']), 'Actual author label required')
    pinned, file_identities = {}, set()
    for ref in record['subjects'] + record['sources']:
        require(isinstance(ref, dict) and set(ref) == {'path', 'sha256'} and ref['path'] not in pinned, 'Unique pinned evidence required')
        path = local(workspace, ref['path'])
        info = path.stat()
        identity = (info.st_dev, info.st_ino) if info.st_ino else path
        require(identity not in file_identities, 'Evidence aliases cannot share a file across App roles')
        file_identities.add(identity)
        data = read(path)
        require(sha(data) == ref['sha256'], 'Stale App assessment evidence')
        pinned[ref['path']] = data.decode('utf-8-sig')
    subject_paths = {r['path'] for r in subjects}
    require(bool(record['sources']), 'Business source comparison required')
    source_paths = {r['path'] for r in record['sources']}
    source_roles = record['sourceRoles']
    require(isinstance(source_roles, dict) and set(source_roles) == source_paths and
            set(source_roles.values()) <= {'request', 'decision', 'reference', 'fscr_intake', 'experience', 'instruction', 'previous_review'},
            'Classify every App source provenance role')
    # These paths are supplied by the role-bound case contracts, not reviewer-selected evidence.
    state = parse(read(local(workspace, 'state.json')))
    manifest = parse(read(local(workspace, state['artifacts']['readiness'])))
    current_roles = manifest['instructionContract']['subjectRoles']
    request_path = state['artifacts'].get('request', 'request.md')
    decision_path = state['artifacts'].get('decisions', 'decisions.md')
    require(source_roles.get(request_path) == 'request' and source_roles.get(decision_path) == 'decision',
            'Pin actual original request and consequential decision sources')
    generated = set(current_roles.values()) | {manifest['instructionContract']['experienceContract']['path']}
    require(source_roles.get(manifest['instructionContract']['experienceContract']['path']) == 'experience',
            'App business contract is generated experience evidence, not original business testimony')
    if record['previousReview'] is not None:
        require(source_roles.get(record['previousReview']['path']) == 'previous_review', 'Prior assessment is review evidence, not business testimony')
    if stage == 'build':
        require(all(source_roles.get(p) == 'instruction' for p in current_roles.values()),
                'Build comparison must classify approved instruction subjects separately')
    require(all(source_roles.get(p) not in {'request', 'decision', 'reference'} for p in generated),
            'Generated App outputs cannot become business-source evidence')
    business_paths = {p for p, role in source_roles.items() if role in {'request', 'decision', 'reference'}}
    primary = current_roles['build-prompt'] if stage == 'instruction' else manifest['buildContract']['plan']
    require(primary in subject_paths, 'Actual instruction/design must be an assessed subject')
    require(experience['kind'] == 'agentic_application', 'App rubric does not grade Fusion Claw')
    writes = any(a['effect'] != 'read_only' for a in experience['actions'])
    requirements_path = current_roles['requirements']
    require(requirements_path in pinned, 'Pin the current role-bound requirements')
    requirements = set(re.findall(r'^\|\s*(REQ-\d{3})\s*\|', pinned[requirements_path], re.M))
    require(requirements, 'Stable REQ IDs required')
    judged = False
    def citations(refs, needed=False, comparison=False):
        require(isinstance(refs, list), 'Quoted evidence must be a list')
        seen = set()
        for ref in refs:
            require(isinstance(ref, dict) and set(ref) == {'path', 'quote'} and ref['path'] in pinned and text(ref['quote']), 'Cite pinned App evidence')
            require(ref['quote'].replace('\r\n', '\n') in pinned[ref['path']].replace('\r\n', '\n'), 'App quote not found')
            seen.add(ref['path'])
        if needed:
            require(primary in seen, 'Assess the actual instruction/design, not a checklist alone')
        if comparison:
            require(bool(seen & business_paths), 'Compare App output against original/decision/reference business sources')
    def finding(row, applicable=True, comparison=False):
        nonlocal judged
        require(isinstance(row, dict) and set(row) == {'status', 'finding', 'owner', 'nextAction', 'evidence'}, 'Invalid App finding')
        status = row['status']
        require(status in STATES and all(text(row[k]) for k in ('finding', 'owner', 'nextAction')), 'App finding needs status/owner/action')
        require(applicable or status in {'not_applicable', 'unassessed'}, 'Excluded criterion needs a reason, not free points')
        require(not applicable or status != 'not_applicable', 'Applicable App control cannot be waived')
        assessed = status in {'pass', 'partial', 'fail', 'not_applicable'}
        citations(row['evidence'], assessed, comparison and assessed)
        judged |= assessed
        return status
    require(set(record['dimensions']) == set(WEIGHTS), 'Assess all ten App dimensions')
    ratings, statuses, exclusions, mapped, criterion_stops = {}, [], [], set(), []
    for key, dim in policy['dimensions'].items():
        row = record['dimensions'][key]
        require(set(row) == {'score', 'requirementIds', 'criteria'} and set(row['criteria']) == set(dim['criteria']), 'Missing App dimension/criteria')
        ids = row['requirementIds']
        require(isinstance(ids, list) and len(set(ids)) == len(ids) and set(ids) <= requirements, 'Unknown/duplicate App requirement mappings')
        mapped.update(ids)
        current = []
        for cid, criterion in dim['criteria'].items():
            applicable = criterion['appliesWhen'] == 'always' or writes
            status = finding(row['criteria'][cid], applicable, key in {'D1', 'D2', 'D3', 'D9'})
            if cid in policy['hardStopCriteria'] and status in {'partial', 'fail', 'blocked', 'unassessed'}:
                criterion_stops.append(cid)
            if status == 'not_applicable':
                exclusions.append(cid)
            else:
                current.append(status)
        score = row['score']
        if any(s in {'blocked', 'unassessed'} for s in current):
            require(score is None, 'Unknown App criteria cannot receive scores')
        elif any(s in {'partial', 'fail'} for s in current):
            require(type(score) is int and score in {0, 1}, 'App defects cannot score 2')
        else:
            require(type(score) is int and score == 2, 'All applicable App criteria passed: score 2 required')
        if score is not None:
            require(bool(ids), 'Scored App dimension needs requirement mappings')
        ratings[key] = {'score': score, 'weight': WEIGHTS[key]}
        statuses += current
    require(set(record['gates']) == GATES, 'All App hard gates required')
    gate_states = {key: finding(row) for key, row in record['gates'].items()}
    if gate_states['placeholders'] == 'pass':
        placeholder = re.compile(r'<(?:resolve|replace|insert|fill|to be|tbd|todo|your\s)[^>]*>|<<\s*e\.g\.|^\s*(?:TODO|TBD)\s*[:.]?\s*$', re.I | re.M)
        require(not any(placeholder.search(pinned[path]) for path in subject_paths),
                'Unresolved template placeholder in App deliverable')
    # FSCR choice is validated structurally, not merely attested by the reviewer.
    if stage == 'instruction':
        require(source_roles.get('fscr-intake.json') == 'fscr_intake', 'Pin the optional FSCR checkpoint')
        checkpoint = module('fscr_intake').assess(parse(pinned['fscr-intake.json'].encode('utf-8')),
                                                  {p: pinned[p] for p in business_paths})
        if gate_states['fscr_choice'] == 'pass':
            require(checkpoint['eligible'], 'FSCR intake choice not satisfied: ' + '; '.join(checkpoint['issues']))
    # Build binding inventory includes native view behavior, not just REST operations.
    expected = {'view:' + v['id']: 'read_only' for v in experience['views']}
    expected.update({'action:' + a['id']: a['effect'] for a in experience['actions']})
    require(isinstance(record['bindings'], list), 'App bindings must be a list')
    bindings = {}
    for row in record['bindings']:
        require(isinstance(row, dict) and set(row) == {'id', 'effect', 'kind', 'status', 'target', 'evidence'}, 'Invalid App binding')
        require(row['id'] in expected and row['id'] not in bindings and row['effect'] == expected[row['id']], 'Unexpected/duplicate App binding or effect mismatch')
        require(row['kind'] in {'operation', 'native'} and row['status'] in {'verified', 'gap'} and text(row['target']), 'Named verified binding or explicit gap required')
        require(row['effect'] == 'read_only' or row['kind'] == 'operation', 'Mutation needs verified supported operation')
        citations(row['evidence'], row['status'] == 'verified')
        bindings[row['id']] = row
    if stage == 'instruction':
        require(not bindings, 'Technical bindings belong to aistudio build review')
    binding_blocked = stage == 'build' and (set(bindings) != set(expected) or any(b['status'] != 'verified' for b in bindings.values()))
    if gate_states['platform_safety'] == 'pass':
        require(not binding_blocked, 'Missing/gap App bindings block platform safety')
    require(isinstance(record['findings'], list), 'Versioned findings list required')
    identifiers, blocking, closed = set(), [], []
    for row in record['findings']:
        require(isinstance(row, dict) and set(row) == {'id', 'dimension', 'severity', 'status', 'introducedVersion', 'closedVersion', 'owner', 'nextAction', 'evidence'}, 'Invalid versioned App finding')
        require(text(row['id']) and row['id'] not in identifiers and row['dimension'] in WEIGHTS, 'Unique mapped finding required')
        identifiers.add(row['id'])
        require(row['severity'] in {'critical', 'major', 'minor'} and row['status'] in {'open', 'closed'}, 'Invalid defect severity/status')
        require(all(text(row[k]) for k in ('introducedVersion', 'owner', 'nextAction')), 'Finding version/owner/action required')
        citations(row['evidence'], row['status'] == 'closed')
        require((text(row['closedVersion']) if row['status'] == 'closed' else row['closedVersion'] is None), 'Closure needs version and verification evidence')
        if row['status'] == 'closed':
            closed.append(row['id'])
        elif row['severity'] in {'critical', 'major'}:
            blocking.append(row['id'])
    for key, row in record['dimensions'].items():
        if any(c['status'] in {'partial', 'fail'} for c in row['criteria'].values()):
            require(any(f['dimension'] == key and f['status'] == 'open' for f in record['findings']),
                    'Every recorded App defect needs an open severity-tagged finding')
    if any(s in {'partial', 'fail'} for s in gate_states.values()):
        require(bool(blocking), 'Failed App hard gate needs a Critical/Major finding')
    previous = record['previousReview']
    if previous is not None:
        require(previous in record['sources'], 'Previous review must be pinned as source evidence')
        old = parse(pinned[previous['path']].encode('utf-8'))
        require(old.get('policyVersion') == POLICY and old.get('stage') == stage, 'Previous review stage/policy mismatch')
        require({f['id'] for f in old['findings']} <= identifiers, 'Prior findings cannot disappear during rescore')
        for before in old['findings']:
            after = next(f for f in record['findings'] if f['id'] == before['id'])
            require(before['introducedVersion'] == after['introducedVersion'] and before['severity'] == after['severity'], 'Do not silently downgrade prior finding severity/provenance')
    if judged:
        reviewer = record['reviewer']
        require(isinstance(reviewer, dict) and set(reviewer) == {'id', 'kind'} and text(reviewer['id']) and reviewer['kind'] in {'human', 'coordinator', 'independent_ai'}, 'Actual App reviewer provenance required')
        require(reviewer['kind'] != 'independent_ai' or reviewer['id'] != record['authorId'], 'Author is not independent reviewer')
        date.fromisoformat(record['reviewDate'])
        require(record['subjectDigest'] == digest(record), 'App review input digest changed')
    else:
        require(record['reviewer'] is None and record['reviewDate'] is None and record['subjectDigest'] is None, 'Unassessed scaffold cannot claim review')
    score = None if any(r['score'] is None for r in ratings.values()) else sum(r['score'] * r['weight'] for r in ratings.values())
    band = common.rating_band(score, 50, policy['ratingBands'])
    hard_stops = [key for key, status in gate_states.items() if status != 'pass']
    blocked = bool(hard_stops or criterion_stops or blocking or binding_blocked or any(r['score'] == 0 for r in ratings.values()))
    eligible = not blocked and band == 'pass'
    if eligible:
        require(requirements <= mapped, 'Map every App requirement in the assessment')
    return {'policyVersion': POLICY, 'stage': stage, 'eligible': eligible,
            'outcome': 'blocked' if blocked else 'unassessed' if score is None else 'pass' if eligible else 'needs_revision',
            'weightedScore': score, 'weightedMaximum': 50, 'percentage': None if score is None else score * 2,
            'ratingBand': band, 'hardStops': hard_stops, 'blockingFindings': blocking, 'closedFindings': closed,
            'mandatoryCriterionStops': criterion_stops, 'ratingBands': policy['ratingBands'],
            'excludedCriteria': exclusions, 'dimensions': ratings,
            'improvementAction': 'full_rewrite_and_reassess' if band == 'rewrite_required' else 'resolve_findings_and_reassess' if not eligible else 'none',
            'limit': 'Checks recorded judgments, quotations, hashes and declarations; not a semantic judge, identity authority, native capability proof or permission.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=['prepare', 'check'])
    parser.add_argument('--workspace', required=True, type=Path)
    parser.add_argument('--stage', required=True, choices=['instruction', 'build'])
    parser.add_argument('--record', default='app-rubric-review.json')
    parser.add_argument('--author')
    parser.add_argument('--sources', nargs='*', default=['request.md', 'decisions.md', 'fscr-intake.json'])
    args = parser.parse_args()
    try:
        workspace = args.workspace.resolve(strict=True)
        state = parse(local(workspace, 'state.json').read_bytes())
        manifest = parse(local(workspace, state['artifacts']['readiness']).read_bytes())
        require(manifest['artifactProfile'] == 'agentic_application' and 'autonomous_outcomes' not in manifest['features'], 'Agentic App profile required')
        subjects = manifest['instructionContract']['subjects'] if args.stage == 'instruction' else manifest['buildContract']['subjects']
        versions = {k: state['versions'][k] for k in ('requirements', 'specification')}
        experience_ref = manifest['instructionContract']['experienceContract']
        experience = parse(local(workspace, experience_ref['path']).read_bytes())
        if args.operation == 'prepare':
            require(text(args.author), 'Preparation needs author label')
            sources = [{'path': p, 'sha256': sha(local(workspace, p).read_bytes())} for p in args.sources]
            sources.append(experience_ref)
            if args.stage == 'build':
                sources += manifest['instructionContract']['subjects']
            record = prepare(workspace, args.stage, subjects, versions, sources, args.author)
            prior = (manifest['instructionContract'] if args.stage == 'instruction' else manifest.get('buildContract', {})).get('appRubric')
            if prior:
                old_data = local(workspace, prior['path']).read_bytes()
                require(sha(old_data) == prior['sha256'], 'Preserve/reconcile changed prior App review before rescore')
                old = parse(old_data)
                require(old['stage'] == args.stage and old['policyVersion'] == POLICY, 'Previous assessment needs explicit policy/stage migration')
                record['previousReview'] = prior
                record['sources'].append(prior)
                record['sourceRoles'][prior['path']] = 'previous_review'
                # Preserve IDs/severity/provenance; reassess closure against new version.
                record['findings'] = [{**f, 'status': 'open', 'closedVersion': None, 'evidence': [],
                                       'nextAction': 'Reassess prior finding/closure against current version.'}
                                      for f in old['findings']]
            # Preparation grants no score or approval and cannot overwrite evidence.
            target = Path(args.record)
            require(not target.is_absolute() and '..' not in target.parts and ':' not in args.record and '\\' not in args.record, 'Record must be case-relative')
            require((workspace / target).parent.resolve(strict=True).is_relative_to(workspace), 'Record escapes case')
            with (workspace / target).open('x', encoding='utf-8') as handle:
                handle.write(json.dumps(record, indent=2) + '\n')
            print(json.dumps({'outcome': 'prepared_unassessed', 'grantsApproval': False}))
            return 0
        readiness = module('readiness')
        snapshot = readiness.Snapshot(workspace)
        state = snapshot.object(readiness.local_file(workspace, 'state.json'))
        manifest = snapshot.object(readiness.local_file(workspace, state['artifacts']['readiness']))
        contract = manifest['instructionContract'] if args.stage == 'instruction' else manifest.get('buildContract', {})
        require(contract.get('appRubric', {}).get('path') == args.record, 'Check the registered App assessment path')
        result = readiness.app_rubric_contract(workspace, state, manifest, snapshot, args.stage)
        snapshot.assert_current()
        print(json.dumps(result, indent=2))
        return 0 if result['eligible'] else 2
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(json.dumps({'outcome': 'invalid', 'eligible': False, 'reason': str(exc)}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
