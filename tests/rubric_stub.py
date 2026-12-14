"""Synthetic record construction for control tests only; never a semantic judge."""
import json
from pathlib import Path
from core import workflow_rubric as rubric


def synthetic_record(workspace,context=None):
    workspace=Path(workspace)
    for name in ('request.md','decisions.md'):
        if not (workspace/name).exists():
            (workspace/name).write_text('Synthetic original business evidence for control tests only.',encoding='utf-8')
    offer='Synthetic test offer: use FSCR setup checks, reference guidance only, or skip; examples include absence types.'
    answer='Synthetic test answer: skip FSCR skills and checks for this intake.'
    decision_path=workspace/'decisions.md'
    text=decision_path.read_text(encoding='utf-8')
    if offer not in text:
        decision_path.write_text(text+'\n'+offer+'\n'+answer+'\n',encoding='utf-8')
    (workspace/'fscr-intake.json').write_text(json.dumps({'schemaVersion':'1.0',
        'offer':{'status':'offered','examples':['absence types'],'evidence':{'path':'decisions.md','quote':offer}},
        'choice':{'status':'declined','evidence':{'path':'decisions.md','quote':answer}},
        'use':{'referenceConsulted':False,'connectedChecks':0},'checks':[]},indent=2)+'\n',encoding='utf-8')
    context=context or {'workflowKind':'standalone','writeMode':'confirm','dataAccess':True,'recordLookup':True,'compoundRequests':'supported'}
    record=rubric.initialize(workspace,context,'synthetic-author',decisions='decisions.md')
    record.update(reviewer={'id':'synthetic-evaluator','kind':'coordinator'},reviewDate='2026-11-24')
    definition,_=rubric.definition(lambda p:p.read_bytes())
    state=json.loads((workspace/'state.json').read_text())
    instruction=state['artifacts']['build-prompt']
    quotes=[{'path':instruction,'quote':(workspace/instruction).read_text(encoding='utf-8')},
            {'path':'request.md','quote':(workspace/'request.md').read_text(encoding='utf-8')}]
    for key,dimension in definition['dimensions'].items():
        record['dimensions'][key]['requirementIds']=['REQ-001']
        record['dimensions'][key]['score']=2
        record['dimensions'][key]['rationale']='Synthetic control fixture, not a real semantic quality assessment.'
        for identifier,criterion in dimension['criteria'].items():
            applicable=rubric.applies(criterion['appliesWhen'],context)
            record['dimensions'][key]['criteria'][identifier]={'status':'pass' if applicable else 'not_applicable',
                'finding':'Synthetic passed declaration.' if applicable else 'Excluded by synthetic applicability context.',
                'owner':'synthetic evaluator','nextAction':'No actual workflow or approval is established.',
                'evidence':quotes if applicable else [quotes[1]]}
    record['subjectDigest']=rubric.subject_digest(record)
    return record


def attach(workspace,manifest):
    workspace=Path(workspace)
    record=synthetic_record(workspace)
    path=workspace/'workflow-rubric-review.json'
    data=(json.dumps(record,indent=2)+'\n').encode('utf-8')
    path.write_bytes(data)
    manifest['instructionContract']['workflowRubric']={'path':path.name,'sha256':rubric.sha(data)}
    import business_rules_stub
    business_rules_stub.attach(workspace, manifest)
    return record
