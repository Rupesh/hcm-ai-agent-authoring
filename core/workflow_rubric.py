"""Validate evidence-backed D1-D7 assessments; never generate semantic ratings."""
import argparse
from datetime import date
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import re

POLICY = 'workflow-instruction-rubric-1.5'
DEFINITION = Path(__file__).with_name('workflow-rubric.json')
WEIGHTS = {'D1':3,'D2':3,'D3':3,'D4':2,'D5':2,'D6':2,'D7':1}
ROLES = ('requirements','workflow-spec','build-prompt','acceptance-tests','business-review','builder-obligations')
STATUSES = {'pass','fail','unassessed','blocked','not_applicable'}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def unique(pairs):
    result = {}
    for key,value in pairs:
        if key in result:
            raise ValueError('Duplicate rubric/evaluation key')
        result[key]=value
    return result


def parse(data):
    value=json.loads(data.decode('utf-8-sig'),object_pairs_hook=unique)
    if not isinstance(value,dict):
        raise ValueError('Rubric/evaluation must be an object')
    return value


def require(condition,message):
    if not condition:
        raise ValueError(message)


def text(value):
    return isinstance(value,str) and bool(value.strip()) and not (value.strip().startswith('<') and value.strip().endswith('>'))


def local(workspace,value):
    require(isinstance(value,str) and value and '\\' not in value and ':' not in value,'Use case-relative rubric evidence paths')
    relative=Path(value)
    require(not relative.is_absolute() and '..' not in relative.parts,'Rubric evidence escapes workspace')
    path=(workspace/relative).resolve(strict=True)
    require(path.is_relative_to(workspace) and path.is_file(),'Rubric evidence must stay in the case')
    return path


def definition(read):
    data=read(DEFINITION)
    value=parse(data)
    require(value.get('schemaVersion')=='1.0' and value.get('policyVersion')==POLICY and value.get('stage')=='instruction' and value.get('weightedMaximum')==32,'Unknown workflow rubric policy/stage')
    require(set(value['dimensions'])==set(WEIGHTS),'All seven rubric dimensions are required')
    for key,dimension in value['dimensions'].items():
        require(type(dimension['weight']) is int and dimension['weight']==WEIGHTS[key] and set(dimension['scoreAnchors'])=={'0','1','2'},'Rubric weights/anchors changed')
        require(isinstance(dimension['criteria'],dict) and dimension['criteria'] and any(c['appliesWhen']=='always' for c in dimension['criteria'].values()),'Each dimension needs unconditional criteria')
        for identifier,criterion in dimension['criteria'].items():
            require(identifier.startswith(key+'.') and criterion['appliesWhen'] in {'always','data','lookup','write','compound','embedded'} and text(criterion['description']),'Invalid rubric criterion')
    bands=value.get('ratingBands')
    require(isinstance(bands,dict) and set(bands)=={'passPercent','borderlinePercent'},'Explicit pass/borderline bands required')
    require(all(type(v) in {int,float} and 0<=v<=100 and math.isfinite(v) for v in bands.values())
            and 0<=bands['borderlinePercent']<bands['passPercent']<=100,'Invalid pass/borderline percentage bands')
    criteria={i for d in value['dimensions'].values() for i in d['criteria']}
    stops=value.get('hardStopCriteria')
    require(isinstance(stops,list) and stops and all(isinstance(i,str) and i in criteria for i in stops)
            and len(stops)==len(set(stops)),'Invalid rubric hard-stop criteria')
    return value,sha(data)


def rating_band(points,maximum,bands):
    """Compare raw values; never round a score up across an approval threshold."""
    if points is None:
        return None
    if points*100>=maximum*bands['passPercent']:
        return 'pass'
    if points*100>=maximum*bands['borderlinePercent']:
        return 'borderline'
    return 'rewrite_required'


def applies(condition,context):
    return {'always':True,'data':context['dataAccess'],'lookup':context['recordLookup'],
            'write':context['writeMode']!='none','compound':context['compoundRequests']=='supported',
            'embedded':context['workflowKind']=='app_backed'}[condition]


def subject_digest(record):
    payload={k:record[k] for k in ('stage','policyVersion','rubricSha256','versions','subjects','sources','context','authorId')}
    payload['subjects']=sorted(payload['subjects'],key=lambda r:r['path'])
    payload['sources']=sorted(payload['sources'],key=lambda r:(r['path'],r['role']))
    return sha(json.dumps(payload,sort_keys=True,ensure_ascii=False).encode('utf-8'))


def assess(workspace,record,*,subjects,versions,reader=None):
    workspace=Path(workspace).resolve(strict=True)
    read=reader or (lambda path:path.read_bytes())
    rubric,rubric_hash=definition(read)
    require(set(record)=={'schemaVersion','policyVersion','stage','rubricSha256','versions','subjects','sources','context','authorId','reviewer','reviewDate','subjectDigest','dimensions'},'Invalid rubric record fields')
    require(record['schemaVersion']=='1.0' and record['policyVersion']==POLICY and record['stage']=='instruction','Only instruction-stage rubric evidence is accepted')
    require(record['rubricSha256']==rubric_hash,'Rubric changed; reassess under its actual current version/hash')
    require(record['versions']==versions,'Rubric assessment versions are stale')
    require(isinstance(record['subjects'],list) and len(record['subjects'])==len(subjects)
            and sorted(record['subjects'],key=lambda r:r['path'])==sorted(subjects,key=lambda r:r['path']),'Rubric must assess the exact six instruction subjects')
    context=record['context']
    require(isinstance(context,dict) and set(context)=={'workflowKind','writeMode','dataAccess','recordLookup','compoundRequests'},'Explicit rubric applicability context required')
    require(context['workflowKind'] in {'standalone','app_backed'} and context['writeMode'] in {'none','direct','confirm'}
            and type(context['dataAccess']) is bool and type(context['recordLookup']) is bool
            and context['compoundRequests'] in {'supported','not_applicable'},'Invalid applicability context')
    require(context['dataAccess'] or not context['recordLookup'] and context['writeMode']=='none','Record lookup/writes require declared data access')
    require(text(record['authorId']),'Record the instruction author identity/label')
    evidence_text={}
    def pinned(ref,source=False):
        wanted={'path','sha256','role'} if source else {'path','sha256'}
        require(isinstance(ref,dict) and set(ref)==wanted,'Invalid evidence fingerprint')
        require(isinstance(ref['sha256'],str) and re.fullmatch(r'[a-f0-9]{64}',ref['sha256']),'Evidence needs an actual SHA-256')
        data=read(local(workspace,ref['path']))
        require(sha(data)==ref['sha256'],'Missing/stale rubric source or subject evidence')
        evidence_text[ref['path']]=data.decode('utf-8-sig')
    for ref in record['subjects']:
        pinned(ref)
    sources=record['sources']
    require(isinstance(sources,list) and sources,'Original request evidence is required')
    paths=set(evidence_text)
    source_paths=set()
    for ref in sources:
        require(isinstance(ref,dict) and ref.get('role') in {'request','decision','reference','fscr_intake'} and ref.get('path') not in paths,'Sources must be distinct from instruction subjects and each other')
        pinned(ref,True)
        paths.add(ref['path'])
        source_paths.add(ref['path'])
    require(any(r['role']=='request' for r in sources),'Original request must be among evaluation sources')
    checkpoints=[r for r in sources if r['role']=='fscr_intake']
    judged=any(row.get('score') is not None or any(v.get('status')!='unassessed' for v in row.get('criteria',{}).values()) for row in record.get('dimensions',{}).values())
    checkpoint={'grade':None,'maximum':2,'eligible':False,'choice':'pending','issues':['Checkpoint not assessed; scaffold grants no permission']}
    try:
        require(len(checkpoints)==1,'One pinned FSCR intake checkpoint source is required; offer and record the user choice')
        spec=importlib.util.spec_from_file_location('_hcm_fscr_intake',Path(__file__).with_name('fscr_intake.py'))
        checkpoint_module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(checkpoint_module)
        checkpoint_sources={r['path']:evidence_text[r['path']] for r in sources if r['role']!='fscr_intake'}
        checkpoint=checkpoint_module.assess(parse(evidence_text[checkpoints[0]['path']].encode('utf-8')),checkpoint_sources)
        checkpoint_finding=record.get('dimensions',{}).get('D2',{}).get('criteria',{}).get('D2.fscr_intake',{})
        # Preserve honest failed/blocked/unassessed judgments. The normal
        # criterion/score rules keep these ineligible; do not turn progress
        # evidence into a malformed record or alter the reviewer's ratings.
        if checkpoint_finding.get('status')=='pass':
            require(checkpoint['eligible'],'FSCR intake checkpoint needs work: '+'; '.join(checkpoint['issues']))
    except ValueError as exc:
        if judged:
            raise
        checkpoint['issues']=[str(exc)]
    require(set(record['dimensions'])==set(WEIGHTS),'Assess D1-D7 exactly once')
    # Subject roles are checked by readiness; standalone caller supplies the role path.
    roles=subjects_by_role(workspace,read)
    require(len(record['subjects'])==6 and len({r['path'] for r in record['subjects']})==6
            and {r['path'] for r in record['subjects']}==set(roles.values()),'Exactly the six current subject roles must be evaluated')
    instruction_path=roles['build-prompt']
    requirement_ids=set(re.findall(r'^\| (REQ-\d{3}) \|',evidence_text[roles['requirements']],re.M))
    require(bool(requirement_ids),'Rubric needs stable requirement IDs in the reviewed requirements table')
    statuses=[]
    findings=[]
    ratings={}
    assessed_weight=0
    any_judgment=False
    mapped=set()
    for key,dimension in rubric['dimensions'].items():
        row=record['dimensions'][key]
        require(isinstance(row,dict) and set(row)=={'score','rationale','requirementIds','criteria'} and text(row['rationale']),'Dimension needs score/rationale/requirementIds/criteria')
        ids=row['requirementIds']
        require(isinstance(ids,list) and all(isinstance(i,str) for i in ids) and len(ids)==len(set(ids)) and set(ids)<=requirement_ids,'Rubric references unknown/duplicate requirement IDs')
        mapped.update(ids)
        require(set(row['criteria'])==set(dimension['criteria']),'Every rubric criterion must be assessed exactly once')
        dimension_status=[]
        for identifier,criterion in dimension['criteria'].items():
            result=row['criteria'][identifier]
            require(isinstance(result,dict) and set(result)=={'status','finding','owner','nextAction','evidence'},'Invalid criterion finding shape')
            status=result['status']
            require(status in STATUSES and all(text(result[k]) for k in ('finding','owner','nextAction')),'Criterion needs state/finding/owner/next action')
            applicable=applies(criterion['appliesWhen'],context)
            require(not applicable or status!='not_applicable','Applicable criteria cannot be waived')
            require(applicable or status in {'unassessed','not_applicable'},'Review excluded criteria as not applicable, with evidence/reason')
            refs=result['evidence']
            require(isinstance(refs,list),'Criterion evidence must be a list')
            seen=set()
            for citation in refs:
                require(isinstance(citation,dict) and set(citation)=={'path','quote'} and citation['path'] in evidence_text and text(citation['quote']),'Cite pinned source/subject text')
                # Quote matching tolerates Windows/POSIX newline presentation only;
                # fingerprints still bind the exact original file bytes.
                require(citation['quote'].replace('\r\n','\n') in evidence_text[citation['path']].replace('\r\n','\n'),
                        'Quoted evidence does not occur in its pinned file')
                seen.add(citation['path'])
            if status in {'pass','fail','not_applicable'}:
                any_judgment=True
                require(bool(refs),'Assessed/NA criteria need actual quoted evidence')
                if status!='not_applicable':
                    require(instruction_path in seen,'Score the instruction itself, not a checklist declaration')
                    if key in {'D1','D2','D3'}:
                        require(bool(seen & source_paths),'D1-D3 need a quoted source comparison as well as instruction evidence')
            if status!='not_applicable':
                statuses.append(status)
                dimension_status.append(status)
            if status!='pass' and status!='not_applicable':
                findings.append({'criterion':identifier,**result})
        score=row['score']
        if any(s in {'unassessed','blocked'} for s in dimension_status):
            require(score is None,'Unknown/blocked criteria must not become numerical ratings')
        elif 'fail' in dimension_status:
            require(type(score) is int and score in {0,1},'Recorded defects cannot receive score 2')
        else:
            require(type(score) is int and score==2,'All applicable criteria passed: score must be 2')
            if key=='D4':
                lean=[v for i,v in row['criteria'].items() if i!='D4.budget' and v['status']=='pass']
                require(len(lean)>=4,'D4 requires budget obligation plus at least four applicable lean rules')
        ratings[key]={'score':score,'weight':dimension['weight'],'points':None if score is None else score*dimension['weight']}
        if score is not None:
            assessed_weight+=dimension['weight']
        if any(v['status'] in {'pass','fail','not_applicable'} for v in row['criteria'].values()):
            require(bool(ids),'An assessed dimension needs explicit requirement mappings')
    if any_judgment:
        reviewer=record['reviewer']
        require(isinstance(reviewer,dict) and set(reviewer)=={'id','kind'} and text(reviewer['id']) and reviewer['kind'] in {'human','independent_ai','coordinator'},'Record actual reviewer and method')
        if reviewer['kind']=='independent_ai':
            require(reviewer['id']!=record['authorId'],'An author cannot declare itself an independent reviewer')
        date.fromisoformat(record['reviewDate'])
        require(record['subjectDigest']==subject_digest(record),'Review does not cover the current source/subject/context/rubric inputs')
    else:
        require(record['reviewer'] is None and record['reviewDate'] is None and record['subjectDigest'] is None,'Unassessed scaffold must not invent a review')
    complete=assessed_weight==sum(WEIGHTS.values())
    score=sum(v['points'] for v in ratings.values()) if complete else None
    band=rating_band(score,32,rubric['ratingBands'])
    hard_stops=[f['criterion'] for f in findings if f['status']=='fail' and f['criterion'] in rubric['hardStopCriteria']]
    hard_stops += [key+':zero_score' for key,row in ratings.items() if row['score']==0]
    outcome=('needs_revision' if hard_stops else 'blocked' if 'blocked' in statuses else 'unassessed' if 'unassessed' in statuses
             else 'pass' if band=='pass' else 'needs_revision')
    if outcome=='pass':
        require(requirement_ids<=mapped,'Rubric must cover every in-scope requirement')
    return {'policyVersion':POLICY,'stage':'instruction','outcome':outcome,'eligible':outcome=='pass','weightedScore':score,'weightedMaximum':32,
            'percentage':None if score is None else score/32*100,'assessedWeight':assessed_weight,'totalWeight':16,'dimensions':ratings,
            'ratingBand':band,'ratingBands':rubric['ratingBands'],'hardStops':hard_stops,'fscrIntake':checkpoint,
            'improvementAction':('resolve_hard_stops_and_complete_assessment' if score is None and hard_stops else 'complete_assessment' if score is None else 'full_rewrite_and_reassess' if band=='rewrite_required'
                                 else 'resolve_hard_stops_and_reassess' if hard_stops else 'targeted_revision_and_reassess' if band=='borderline' else 'none'),
            'targetPercent':rubric['ratingBands']['passPercent'],'rewriteExecuted':False,
            'findings':findings,'reviewer':record['reviewer'],
            'limit':'Validates recorded semantic judgments, literal quotes and fingerprints; does not independently infer meaning, authenticate reviewers, verify native capability or execute tests.'}


def subjects_by_role(workspace,read):
    state=parse(read(local(workspace,'state.json')))
    return {key:state['artifacts'][key] for key in ROLES}


def initialize(workspace,context,author,request='request.md',decisions=None):
    workspace=Path(workspace).resolve(strict=True)
    read=lambda path:path.read_bytes()
    rubric,rubric_hash=definition(read)
    state=parse(read(local(workspace,'state.json')))
    roles=subjects_by_role(workspace,read)
    subjects=[{'path':p,'sha256':sha(read(local(workspace,p)))} for p in roles.values()]
    sources=[{'role':'request','path':request,'sha256':sha(read(local(workspace,request)))}]
    if decisions:
        sources.append({'role':'decision','path':decisions,'sha256':sha(read(local(workspace,decisions)))})
    if (workspace/'fscr-intake.json').exists():
        sources.append({'role':'fscr_intake','path':'fscr-intake.json','sha256':sha(read(local(workspace,'fscr-intake.json')))})
    return {'schemaVersion':'1.0','policyVersion':POLICY,'stage':'instruction','rubricSha256':rubric_hash,
        'versions':{k:state['versions'][k] for k in ('requirements','specification')},'subjects':subjects,'sources':sources,'context':context,
        'authorId':author,'reviewer':None,'reviewDate':None,'subjectDigest':None,
        'dimensions':{key:{'score':None,'rationale':'Unassessed; evaluate actual instruction against source and rubric anchors.','requirementIds':[],
            'criteria':{identifier:{'status':'unassessed','finding':'Not evaluated.','owner':'evaluation owner','nextAction':'Review actual source/instruction and record evidence.','evidence':[]}
                        for identifier in dimension['criteria']}} for key,dimension in rubric['dimensions'].items()}}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation',choices=['prepare','check'])
    parser.add_argument('--workspace',type=Path,required=True)
    parser.add_argument('--record',default='workflow-rubric-review.json')
    parser.add_argument('--author')
    parser.add_argument('--request',default='request.md')
    parser.add_argument('--decisions')
    parser.add_argument('--workflow-kind',choices=['standalone','app_backed'])
    parser.add_argument('--write-mode',choices=['none','direct','confirm'])
    parser.add_argument('--data-access',choices=['yes','no'])
    parser.add_argument('--record-lookup',choices=['yes','no'])
    parser.add_argument('--compound',choices=['supported','not_applicable'])
    args=parser.parse_args()
    try:
        workspace=args.workspace.resolve(strict=True)
        if args.operation=='prepare':
            require(all([args.author,args.workflow_kind,args.write_mode,args.data_access,args.record_lookup,args.compound]),'Preparation needs explicit author and all applicability options')
            relative=Path(args.record)
            require(not relative.is_absolute() and ':' not in args.record and '\\' not in args.record and '..' not in relative.parts,'Record must remain case-relative')
            target=workspace/relative
            require(target.parent.resolve(strict=True).is_relative_to(workspace),'Record directory escapes case')
            record=initialize(workspace,{'workflowKind':args.workflow_kind,'writeMode':args.write_mode,'dataAccess':args.data_access=='yes',
                'recordLookup':args.record_lookup=='yes','compoundRequests':args.compound},args.author,args.request,args.decisions)
            assess(workspace,record,subjects=record['subjects'],versions=record['versions'])
            with target.open('x',encoding='utf-8') as handle:
                handle.write(json.dumps(record,indent=2)+'\n')
            print(json.dumps({'status':'prepared_unassessed','record':args.record,'grantsApproval':False}))
            return 0
        state=parse((workspace/'state.json').read_bytes())
        manifest=parse(local(workspace,state['artifacts']['readiness']).read_bytes())
        record=parse(local(workspace,args.record).read_bytes())
        result=assess(workspace,record,subjects=manifest['instructionContract']['subjects'],versions={k:state['versions'][k] for k in ('requirements','specification')})
        print(json.dumps(result,indent=2))
        return 0 if result['eligible'] else 2
    except (OSError,ValueError,KeyError,TypeError,AttributeError) as exc:
        print(json.dumps({'eligible':False,'outcome':'invalid','reason':str(exc)}))
        return 2


if __name__=='__main__':
    raise SystemExit(main())
