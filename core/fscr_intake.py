"""Offline intake-choice/evidence assessment; never invokes FSCR or grants access."""
from datetime import datetime


def require(condition, message):
    if not condition:
        raise ValueError(message)


def nonblank(value):
    return isinstance(value,str) and bool(value.strip()) and not (value.strip().startswith('<') and value.strip().endswith('>'))


def assess(record, pinned_text):
    """Assess declared checkpoint evidence against already pinned source bytes.

    Grades assess offering/honoring/recording, never willingness to use FSCR.
    Pinned quotations do not authenticate a user or prove semantic truth.
    """
    require(isinstance(record,dict) and set(record)=={'schemaVersion','offer','choice','use','checks'},'Invalid FSCR intake checkpoint shape')
    require(record['schemaVersion']=='1.0','Unknown FSCR intake checkpoint schema')
    def citation(ref):
        require(isinstance(ref,dict) and set(ref)=={'path','quote'} and nonblank(ref['path']) and nonblank(ref['quote']),'FSCR checkpoint needs actual source quotations')
        require(ref['path'] in pinned_text,'FSCR checkpoint evidence must be a pinned rubric source')
        require(ref['quote'].replace('\r\n','\n') in pinned_text[ref['path']].replace('\r\n','\n'),'FSCR checkpoint quote does not occur in pinned source')
    offer=record['offer'];choice=record['choice'];use=record['use']
    require(isinstance(offer,dict) and set(offer)=={'status','examples','evidence'},'Invalid FSCR offer record')
    require(offer['status'] in {'not_offered','offered','user_requested','user_declined'},'Unknown FSCR offer status')
    require(isinstance(offer['examples'],list) and all(nonblank(v) for v in offer['examples']),'FSCR examples must be business-language strings')
    if offer['status']!='not_offered': citation(offer['evidence'])
    else: require(offer['evidence'] is None,'Unmade offer cannot claim evidence')
    require(isinstance(choice,dict) and set(choice)=={'status','evidence'},'Invalid FSCR choice record')
    require(choice['status'] in {'pending','declined','reference_only','setup_checks_requested'},'Unknown FSCR intake choice')
    if choice['status']!='pending': citation(choice['evidence'])
    else: require(choice['evidence'] is None,'Pending FSCR choice cannot claim an answer')
    require(isinstance(use,dict) and set(use)=={'referenceConsulted','connectedChecks'} and type(use['referenceConsulted']) is bool and type(use['connectedChecks']) is int and use['connectedChecks']>=0,'Invalid FSCR use declaration')
    require(isinstance(record['checks'],list),'FSCR checks must be a list')
    issues=[]
    if offer['status']=='not_offered': issues.append('Offer the optional setup checkpoint before instruction review')
    if offer['status']=='offered' and not offer['examples']: issues.append('Offer relevant business-language setup examples')
    if choice['status']=='pending': issues.append('Await the user choice; silence is not consent')
    if offer['status']=='user_declined' and choice['status']!='declined':
        issues.append('Explicit pre-emptive refusal must remain declined until the user changes choice')
    if offer['status']=='not_offered' and choice['status']!='pending': issues.append('A choice cannot substitute for an unrecorded offer or explicit user request')
    allowed=choice['status']=='setup_checks_requested'
    if choice['status'] in {'pending','declined'} and (use['referenceConsulted'] or use['connectedChecks']):
        issues.append('FSCR refusal/pending choice must be honored for skills and connected checks')
    if not allowed and (use['connectedChecks'] or record['checks']):
        issues.append('Only requested setup-check scope can contain connected check activity')
    if allowed and not record['checks']:
        issues.append('Clarify which setup questions were requested; do not infer blanket consent')
    seen=set()
    for check in record['checks']:
        require(isinstance(check,dict) and set(check)=={'id','question','disposition','owner','nextAction','evidence','observation'},'Invalid FSCR setup-question record')
        require(all(nonblank(check[k]) for k in ['id','question','owner','nextAction']) and check['id'] not in seen,'FSCR checks need unique IDs, question, owner and next action')
        seen.add(check['id'])
        state=check['disposition']
        require(state in {'requested','verified','partial','unavailable','not_run','cancelled'},'Unknown FSCR setup-check disposition')
        require(isinstance(check['evidence'],list),'FSCR result evidence must be a list')
        for ref in check['evidence']: citation(ref)
        observation=check['observation']
        if state in {'verified','partial'}:
            require(check['evidence'],'Observed FSCR results need actual evidence')
            require(isinstance(observation,dict) and set(observation)=={'environment','observedAt','sourceVersion','completeness'} and all(nonblank(v) for v in observation.values()),'Observed FSCR result needs environment, time, source version and completeness')
            try: timestamp=datetime.fromisoformat(observation['observedAt'].replace('Z','+00:00'))
            except ValueError as exc: raise ValueError('FSCR observedAt needs an ISO timestamp') from exc
            require(timestamp.tzinfo is not None and timestamp.utcoffset() is not None,'FSCR observedAt needs an explicit time-zone offset')
            require(observation['completeness']==('complete' if state=='verified' else 'partial'),'Partial FSCR evidence cannot claim verified completeness')
        else:
            require(observation is None,'Unobserved FSCR result cannot claim observation metadata')
    # Reusing suitable dated setup evidence does not imply a new connected
    # call. One call may also answer several questions; do not infer transport
    # activity from the number of logical result records.
    prohibited_use=(choice['status'] in {'pending','declined'} and use['referenceConsulted']) or (not allowed and use['connectedChecks']>0)
    grade=2 if not issues else 0 if offer['status']=='not_offered' or prohibited_use else 1
    return {'grade':grade,'maximum':2,'eligible':not issues,'choice':choice['status'],'issues':issues,
            'limit':'Checks recorded choice, source quotations and result declarations; does not infer meaning, authenticate consent, verify live configuration or authorize package calls.'}
