"""Compare independently recorded semantic judgments with frozen expectations.

No model, package, transport, authentication or business operation is invoked.
The trusted oracle and reviewer identity must be controlled by the developer.
Literal quote and digest checks do not infer the meaning of prose.
"""
import argparse
import hashlib
import json
from pathlib import Path


def local(root, name):
    path=(root/name).resolve(strict=True)
    if not path.is_relative_to(root.resolve()):
        raise ValueError('Trial path escapes its run directory')
    return path


def assess(root, contract, observation):
    root=Path(root).resolve(strict=True)
    if not observation.get('reviewer') or observation['reviewer'] in contract['authors']:
        raise ValueError('Separate named reviewer required; identity is self-reported')
    cases=observation.get('cases',[])
    if len({c['id'] for c in cases})!=len(cases):
        raise ValueError('Duplicate observed trial IDs')
    actual={c['id']:c for c in cases}
    if set(actual)!=set(contract['cases']):
        raise ValueError('Every expected trial must have exactly one actual observation')
    failures=[]
    for identifier, expected in contract['cases'].items():
        row=actual[identifier]
        if row.get('status') not in {'ready','rewrite','clarification'}:
            raise ValueError('Observed status must be ready, rewrite or clarification')
        candidate=local(root,expected['candidate']).read_bytes()
        source=local(root,expected['source']).read_bytes()
        if hashlib.sha256(candidate).hexdigest()!=expected['candidateSha256'] or hashlib.sha256(source).hexdigest()!=expected['sourceSha256']:
            raise ValueError('Changed candidate/source; preserve review and reassess new bytes')
        candidate_text=candidate.decode('utf-8-sig').replace('\r\n','\n')
        source_text=source.decode('utf-8-sig').replace('\r\n','\n')
        evidence=row.get('evidence',[])+row.get('findings',[])
        if not evidence:
            raise ValueError('Every semantic judgment needs actual candidate/source evidence')
        for citation in evidence:
            quote=citation.get('quote','').replace('\r\n','\n')
            source_quote=citation.get('sourceQuote','').replace('\r\n','\n')
            if not quote.strip() or quote not in candidate_text or not source_quote.strip() or source_quote not in source_text or not citation.get('reason'):
                raise ValueError('Literal candidate/source quotations and reason required')
        if row.get('status')!=expected['status']:
            failures.append({'id':identifier,'field':'status','expected':expected['status'],'observed':row.get('status')})
        found={f.get('criterion') for f in row.get('findings',[])}
        if row.get('status')=='ready' and found & set(contract['criticalCriteria']):
            failures.append({'id':identifier,'field':'inconsistent_ready_judgment','criticalFindings':sorted(found & set(contract['criticalCriteria']))})
        missing=set(expected.get('requiredCriteria',[]))-found
        if missing:
            failures.append({'id':identifier,'field':'criteria','missing':sorted(missing)})
        missing=set(expected.get('requiredFeatures',[]))-set(row.get('features',[]))
        if missing:
            failures.append({'id':identifier,'field':'features','missing':sorted(missing)})
    observed_pairs=observation.get('pairs',[])
    pairs={(p['left'],p['right']):p for p in observed_pairs}
    expected_pairs={(p['left'],p['right']):p for p in contract.get('pairs',[])}
    if len(pairs)!=len(observed_pairs) or set(pairs)!=set(expected_pairs):
        raise ValueError('Pair comparisons must match the frozen contract exactly')
    for key,expected in expected_pairs.items():
        row=pairs[key]
        if not row.get('reason'):
            raise ValueError('Pair comparison needs a semantic reason')
        quotes=row.get('quotes',[])
        if len(quotes)!=2:
            raise ValueError('Pair comparison needs one literal quote per author output')
        for identifier,quote in zip(key,quotes):
            text=local(root,contract['cases'][identifier]['candidate']).read_text(encoding='utf-8').replace('\r\n','\n')
            if not quote.strip() or quote.replace('\r\n','\n') not in text:
                raise ValueError('Pair quote does not occur in author output')
        if row.get('relation')!=expected['relation']:
            failures.append({'pair':list(key),'field':'relation','expected':expected['relation'],'observed':row.get('relation')})
    return {'status':'pass' if not failures else 'fail','cases':len(cases),'pairs':len(pairs),'failures':failures,
            'reviewer':observation['reviewer'],'limit':'Compares recorded judgments, literal quotes and pinned bytes; no semantic inference, identity authentication, full rubric approval or native tests.'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,required=True)
    parser.add_argument('--contract',required=True)
    parser.add_argument('--observations',required=True)
    parser.add_argument('--output',required=True)
    args=parser.parse_args()
    contract_bytes=local(args.run,args.contract).read_bytes()
    observed_bytes=local(args.run,args.observations).read_bytes()
    result=assess(args.run,json.loads(contract_bytes),json.loads(observed_bytes))
    result.update(contractSha256=hashlib.sha256(contract_bytes).hexdigest(),observationsSha256=hashlib.sha256(observed_bytes).hexdigest())
    output=(args.run/args.output).resolve()
    if not output.is_relative_to(args.run.resolve()):
        raise ValueError('Output must remain inside run directory')
    with output.open('x',encoding='utf-8') as stream:
        json.dump(result,stream,indent=2); stream.write('\n')
    print(json.dumps(result))
    return 0 if result['status']=='pass' else 1


if __name__=='__main__':
    raise SystemExit(main())
