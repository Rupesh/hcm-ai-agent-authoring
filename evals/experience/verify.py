"""Offline record/canonical comparison checks, not a semantic model judge.

Reads saved exercises only. No generation, native calls or execution authority.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def index(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError('Missing record list')
    result = {}
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get('id'), str) or row['id'] in result:
            raise ValueError('Missing or duplicate record ID')
        result[row['id']] = row
    return result


def review_digest(response):
    """Bind the review to saved output bytes/labels, without authenticating its author."""
    return digest({key: value for key, value in response.items() if key != 'review'})


def verify(fixtures, saved):
    if not isinstance(fixtures, dict) or not isinstance(saved, dict) or fixtures.get('schemaVersion') != '1.1' or saved.get('schemaVersion') != '1.1':
        raise ValueError('Use version 1.1 records with output-bound reviews; preserve legacy runs')
    cases, responses = index(fixtures['cases']), index(saved['responses'])
    if set(cases) != set(responses):
        raise ValueError('Missing or unexpected response records')
    expected_groups = {f'APP-{i:02}' for i in range(1, 13)} | {f'CLAW-{i:02}' for i in range(1, 10)} | {'BOTH-01', 'BOTH-02'}
    if {r['scenario'] for r in cases.values()} != expected_groups:
        raise ValueError('Scenario group coverage is incomplete')
    for identifier, case in cases.items():
        response = responses[identifier]
        if response.get('inputDigest') != digest(case):
            raise ValueError('Stale or misbound input: ' + identifier)
        if not response.get('response', '').strip():
            raise ValueError('Missing actual response: ' + identifier)
        if response.get('meaning') != case['expected']:
            raise ValueError('Canonical interpretation mismatch: ' + identifier)
        topics = response.get('questionTopics')
        if not isinstance(topics, list) or any(not isinstance(t, str) for t in topics) or len(topics) != len(set(topics)) or set(topics) != set(case['questionTopics']):
            raise ValueError('Clarification agenda mismatch: ' + identifier)
        questions = response.get('questions')
        if not isinstance(questions, list) or any(not isinstance(q, str) or not q.strip() for q in questions) or (topics and not questions):
            raise ValueError('Missing actual clarification questions: ' + identifier)
        if type(case.get('draftRequired')) is not bool:
            raise ValueError('Declare whether draft artifacts are required: ' + identifier)
        draft = response.get('draft')
        if case['draftRequired'] or draft is not None:
            if not isinstance(draft, dict) or set(draft) != {'requirements', 'instruction'} or not isinstance(draft['requirements'], dict) or not draft['requirements']:
                raise ValueError('Missing draft artifacts: ' + identifier)
            if any(not re.fullmatch(r'REQ-\d{3}', k) or not isinstance(t, str) or not t.strip() for k, t in draft['requirements'].items()) or not isinstance(draft['instruction'], str) or not draft['instruction'].strip():
                raise ValueError('Empty or invalid requirement/instruction draft: ' + identifier)
        review = response.get('review', {})
        if review.get('method') != 'current_coordinator_semantic_review' or review.get('status') not in {'pass', 'fail', 'blocked'} or not review.get('finding'):
            raise ValueError('Missing scoped coordinator review: ' + identifier)
        if review['status'] != 'pass':
            raise ValueError('Unresolved review outcome: ' + identifier)
        if review.get('subjectDigest') != review_digest(response):
            raise ValueError('Stale output review: ' + identifier)
    comparisons = []
    if not isinstance(fixtures.get('pairs'), dict) or set(fixtures['pairs']) != {'equivalent', 'different'}:
        raise ValueError('Both equivalent and different comparison definitions are required')
    for kind, pairs in fixtures['pairs'].items():
        if not isinstance(pairs, list) or not pairs:
            raise ValueError('Comparison relation has no pairs: ' + kind)
        seen = set()
        for pair in pairs:
            if not isinstance(pair, list) or len(pair) != 2 or any(not isinstance(k, str) or k not in responses for k in pair) or pair[0] == pair[1]:
                raise ValueError('Invalid comparison pair definition')
            a, b = pair
            key = tuple(sorted(pair))
            if key in seen:
                raise ValueError('Duplicate comparison pair')
            seen.add(key)
            left, right = responses[a]['meaning'], responses[b]['meaning']
            common = set(left) & set(right)
            if kind == 'equivalent':
                valid = left == right
                if bool(responses[a].get('draft')) != bool(responses[b].get('draft')):
                    valid = False
                if set(responses[a]['questionTopics']) != set(responses[b]['questionTopics']):
                    valid = False
            else:
                valid = bool(common) and any(left[k] != right[k] for k in common)
            if not valid:
                raise ValueError('Invalid canonical pair: ' + a + ', ' + b)
            comparisons.append({'relation': kind, 'left': a, 'right': b, 'canonicalResult': 'match_expected_relation'})
    return {'status': 'pass', 'scope': 'record_integrity_and_declared_canonical_comparisons', 'scenarioGroups': len(expected_groups),
        'responseVariants': len(cases), 'comparisons': comparisons,
        'semanticReview': 'coordinator_review_recorded; not independently verified by this checker',
        'limit': 'Does not extract meaning from prose, detect all contradictions or authenticate a human approval. Changed output invalidates the recorded review; a newly attested but wrong interpretation still needs independent semantic review.',
        'fixtureDigest': digest(fixtures), 'responseDigest': digest(saved)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True)
    args = parser.parse_args()
    try:
        fixtures = json.loads((args.run / 'fixtures.json').read_text(encoding='utf-8'))
        responses = json.loads((args.run / 'responses.json').read_text(encoding='utf-8'))
        result = verify(fixtures, responses)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(json.dumps({'status':'fail','reason':str(exc)}))
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
