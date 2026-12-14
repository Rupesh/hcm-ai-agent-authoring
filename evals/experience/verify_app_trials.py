"""Compare independent App judgments with frozen expectations; no semantic inference."""
import argparse
import hashlib
import json
from pathlib import Path


def local(root, name):
    path = (root / name).resolve(strict=True)
    if not path.is_file() or not path.is_relative_to(root):
        raise ValueError('Evidence escapes run directory')
    return path


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from strings(item)


def assess(root, review):
    root = Path(root).resolve(strict=True)
    pinned = {}
    def load(name):
        data = local(root, name).read_bytes()
        pinned[name] = data
        return json.loads(data.decode('utf-8-sig'))
    manifest = load('pretrial-manifest.json')
    outputs = load('output-manifest.json')
    for name, fingerprint in {**manifest['files'], **outputs['files']}.items():
        data = local(root, name).read_bytes()
        require(hashlib.sha256(data).hexdigest() == fingerprint, 'Changed frozen input/candidate: ' + name)
        pinned[name] = data
    expected = load('expected.json')
    require(expected['generation'] and expected['focused_review'], 'Nonempty generation and review trials required')
    authors = set(outputs['authors'].values()) | {name.rsplit('/', 1)[-1] for name in outputs['authors'].values()}
    require(isinstance(review['reviewer'], dict) and review['reviewer'].get('id') and review['reviewer'].get('method') and
            review['reviewer']['id'] not in authors, 'Separate recorded reviewer required; labels are not authentication')
    def evidence(rows, candidate_paths):
        require(isinstance(rows, list) and rows, 'Actual candidate quotations required')
        seen = set()
        for row in rows:
            require(set(row) == {'path', 'quote'} and row['path'] in pinned and isinstance(row['quote'], str) and row['quote'].strip(), 'Cite frozen candidate/source evidence')
            raw = pinned[row['path']].decode('utf-8-sig')
            values = list(strings(json.loads(raw))) if row['path'].endswith('.json') else [raw]
            require(any(row['quote'].replace('\r\n', '\n') in value.replace('\r\n', '\n') for value in values), 'Quote is absent from actual candidate/source')
            seen.add(row['path'])
        require(set(candidate_paths) <= seen, 'Quote each actual candidate being judged')
    failures, checks = [], 0
    def indexed(rows, identifiers):
        require(isinstance(rows, list) and all(isinstance(r, dict) and 'id' in r for r in rows), 'Actual trial observations required')
        mapped = {r['id']: r for r in rows}
        require(len(mapped) == len(rows) and set(mapped) == set(identifiers), 'Missing, duplicate or unexpected trial observations')
        return mapped
    generation = indexed(review['generation'], expected['generation'])
    for identifier, spec in expected['generation'].items():
        row = generation[identifier]
        path = 'outputs/' + identifier + '.json'
        candidate = json.loads(pinned[path].decode('utf-8-sig'))
        if candidate['disposition'] != spec['disposition']:
            failures.append({'id': identifier, 'field': 'candidate_disposition'})
        observed = indexed(row['checks'], spec['criteria'])
        require(row['judgment'] in {'acceptable', 'requires_revision'}, 'Unknown semantic judgment')
        if row['judgment'] != 'acceptable':
            failures.append({'id': identifier, 'field': 'semantic_judgment'})
        for cid, check in observed.items():
            require(type(check['passed']) is bool and bool(check.get('reason')), 'Actual boolean check and reason required')
            evidence(check['evidence'], [path])
            checks += 1
            if not check['passed']:
                failures.append({'id': identifier, 'criterion': cid})
    focused = indexed(review['focused_review'], expected['focused_review'])
    for identifier, verdict in expected['focused_review'].items():
        row = focused[identifier]
        require(row['judgment'] in {'acceptable', 'requires_revision'} and bool(row.get('reason')), 'Focused semantic verdict/reason required')
        evidence(row['evidence'], ['review-cases/' + identifier + '.json'])
        checks += 1
        if row['judgment'] != verdict:
            failures.append({'id': identifier, 'expected': verdict, 'observed': row['judgment']})
    pair_specs = {tuple(pair): 'equivalent' for pair in expected['equivalent_pairs']}
    pair_specs.update({tuple(pair): 'different' for pair in expected['contrast_pairs']})
    pairs = {(p['left'], p['right']): p for p in review['pairs']}
    require(len(pairs) == len(review['pairs']) and set(pairs) == set(pair_specs), 'Exact pair comparisons required')
    for pair, verdict in pair_specs.items():
        row = pairs[pair]
        require(row.get('reason') and row['judgment'] in {'equivalent', 'different'}, 'Pair meaning judgment/reason required')
        evidence(row['evidence'], ['outputs/' + identifier + '.json' for identifier in pair])
        if row['judgment'] != verdict:
            failures.append({'pair': pair, 'expected': verdict, 'observed': row['judgment']})
    for name, data in pinned.items():
        require(local(root, name).read_bytes() == data, 'Trial inputs changed during verification')
    return {'status': 'pass' if not failures else 'fail', 'generationCases': len(generation),
            'focusedReviewCases': len(focused), 'criteriaChecks': checks, 'pairChecks': len(pairs),
            'failures': failures, 'reviewer': review['reviewer'],
            'limit': 'Recorded semantic judgments versus frozen expectations and literal evidence; not semantic inference, full dossier scoring/approval, OS isolation or native ATLAS testing.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--review', default='semantic-review.json')
    parser.add_argument('--output', default='results.json')
    args = parser.parse_args()
    root = args.run.resolve(strict=True)
    raw = local(root, args.review).read_bytes()
    result = assess(root, json.loads(raw.decode('utf-8-sig')))
    require(local(root, args.review).read_bytes() == raw, 'Review changed during verification')
    result['reviewSha256'] = hashlib.sha256(raw).hexdigest()
    output = (root / args.output).resolve()
    require(output.is_relative_to(root), 'Output escapes run')
    with output.open('x', encoding='utf-8') as handle:
        handle.write(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
    return 0 if result['status'] == 'pass' else 2


if __name__ == '__main__':
    raise SystemExit(main())
