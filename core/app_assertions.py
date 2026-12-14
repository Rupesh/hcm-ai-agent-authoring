"""Read-only App assertion traceability checks; does not judge business entailment."""
import re

POLICY = 'app-assertion-checks-1.0'


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def text(value):
    return isinstance(value, str) and bool(value.strip()) and value.strip().casefold() not in {'tbd', 'todo', 'pending'}


def assess(cases, requirement_ids, document):
    document = document.replace('\r\n', '\n')
    require(isinstance(cases, list) and bool(cases), 'App assertion plan needs cases')
    headings = list(re.finditer(r'^## (AT-\d{3}[a-z]?)\b[^\n]*$', document, re.M))
    blocks = {m.group(1): document[m.end():headings[i+1].start() if i+1 < len(headings) else len(document)] for i,m in enumerate(headings)}
    require(len(blocks) == len(headings), 'Duplicate App acceptance case heading')
    case_ids, assertion_ids, covered = set(), set(), set()
    count = 0
    for case in cases:
        identifier = case['id']
        require(identifier not in case_ids and identifier in blocks, 'Unique matching App acceptance case required')
        case_ids.add(identifier)
        assertions = case.get('assertions')
        require(isinstance(assertions, list) and assertions, 'Every App case needs explicit assertion mappings')
        require([a.get('expected') for a in assertions] == case['expected'], 'Assertion outcomes must match the case expected outcomes in order')
        case_requirements = set()
        for assertion in assertions:
            require(isinstance(assertion, dict) and set(assertion) == {'id','expected','requirementIds','mappingRationales'}, 'Invalid App assertion shape')
            aid = assertion['id']
            require(isinstance(aid, str) and re.fullmatch(re.escape(identifier) + r'-A[1-9]\d*', aid) and aid not in assertion_ids, 'Unique case-owned assertion ID required')
            assertion_ids.add(aid)
            ids = assertion['requirementIds']
            require(isinstance(ids,list) and ids and len(set(ids)) == len(ids) and set(ids) <= requirement_ids, 'Assertion references unknown/duplicate requirements')
            rationales = assertion['mappingRationales']
            require(isinstance(rationales,dict) and set(rationales) == set(ids) and all(text(v) for v in rationales.values()), 'Each assertion-to-REQ mapping needs its own rationale')
            require(text(assertion['expected']), 'Observable assertion outcome required')
            block = blocks[identifier]
            marker = '### ' + aid + '\n'
            require(block.count(marker) == 1, 'Acceptance document must contain each assertion in its own case')
            start = block.index(marker) + len(marker)
            end = block.find('\n### ', start)
            section = block[start:end if end >= 0 else len(block)]
            require('Requirements: ' + ', '.join(ids) + '.' in section and 'Expected: ' + assertion['expected'] in section, 'Acceptance assertion mapping/outcome differs from pinned case plan')
            for rid, rationale in rationales.items():
                require('Mapping ' + rid + ': ' + rationale in section, 'Acceptance mapping rationale differs from pinned plan')
            case_requirements.update(ids)
            covered.update(ids)
            count += 1
        require(case_requirements == set(case.get('requirementIds',[])), 'Case REQ tags must equal the union of justified assertion mappings')
    require(case_ids == set(blocks), 'Unplanned or missing App acceptance case')
    actual_assertions = re.findall(r'^### (AT-\d{3}[a-z]?-A[1-9]\d*)$', document, re.M)
    require(len(actual_assertions) == len(set(actual_assertions)) and set(actual_assertions) == assertion_ids, 'Unplanned/duplicate App assertion heading')
    require(requirement_ids <= covered, 'Every App requirement needs an actual assertion')
    return {'policyVersion': POLICY, 'status':'pass', 'cases':len(case_ids), 'assertions':count,
            'limit':'Checks pinned IDs, outcomes, rationale presence and document parity; not semantic entailment or test execution.'}
