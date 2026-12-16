"""Read-only checks for the declared Workflow document format, not prose meaning.

Callers supply already fingerprint-checked subject text and the pinned case plan.
This module never repairs files, refreshes digests, grades semantics or invokes tools.
"""
import re

POLICY = 'workflow-document-checks-1.0'
PHASES = {'authoring': 'authoring-review', 'builder': 'aistudio-static', 'runtime': 'oracle-atlas'}
TEST_ID = r'AT-\d{3}(?:[a-z])?'


def require(condition, message):
    if not condition:
        raise ValueError('Workflow document check: ' + message)


def table_rows(text, prefix):
    """Return ID rows only when inside a contiguous Markdown pipe table."""
    rows = {}
    lines = text.splitlines()
    in_table = False
    fenced = False
    for index, line in enumerate(lines):
        if line.lstrip().startswith(('```', '~~~')):
            fenced = not fenced
            in_table = False
            continue
        if fenced:
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        pipe = line.strip().startswith('|') and line.strip().endswith('|')
        separator = pipe and len(cells) >= 2 and all(re.fullmatch(r':?-{3,}:?', c) for c in cells)
        if separator:
            previous = lines[index-1].strip() if index else ''
            in_table = previous.startswith('|') and previous.endswith('|')
            continue
        wanted = pipe and bool(re.fullmatch(prefix, cells[0]))
        if wanted:
            require(in_table, 'detached Markdown row ' + cells[0])
            require(cells[0] not in rows, 'duplicate row ' + cells[0])
            rows[cells[0]] = cells[1:]
        if not pipe:
            in_table = False
    return rows


def indexed_requirements(original, indexed):
    """Append only test references, preserving every approved cell including Area."""
    base, extended = original.splitlines(), indexed.splitlines()
    require(len(base) == len(extended), 'index line count changed')
    headers = [line for line in base if line in ('| ID | Rule |', '| ID | Area | Rule |')]
    require(len(headers) == 1, 'expected one requirements table with optional Area')
    header = headers[0]
    columns = header.count('|') - 1
    start = base.index(header)
    require(base[start:start+2] == [header, '|' + '---|' * columns], 'invalid source header')
    for i, (source, row) in enumerate(zip(base, extended)):
        if i == start:
            require(row == source + ' Acceptance tests |', 'index header changed')
        elif i == start + 1:
            require(row == source + '---|', 'index separator changed')
        elif re.fullmatch(r'\| REQ-\d{3} \|' + r' [^|]+ \|' * (columns - 1), source):
            require(row.startswith(source) and re.fullmatch(
                rf' {TEST_ID}(?:, {TEST_ID})* \|', row[len(source):]), 'index rule or test list changed')
        else:
            require(row == source, 'index changed source text')
    return indexed


def assess(requirements, instruction, acceptance, cases):
    """Validate explicit mappings, control references and test-phase declarations."""
    reqs = table_rows(requirements, r'REQ-\d{3}')
    tests = table_rows(instruction, TEST_ID)
    require(reqs and tests, 'requirements and inline acceptance tables required')
    forward = {}
    for tid, cells in tests.items():
        require(len(cells) >= 2, 'test requires mappings and expected behavior: ' + tid)
        ids = re.findall(r'REQ-\d{3}', cells[0])
        require(ids and len(ids) == len(set(ids)) and set(ids) <= set(reqs), 'unknown/duplicate/missing REQ mapping: ' + tid)
        require(bool(cells[-1].strip()), 'expected behavior missing: ' + tid)
        forward[tid] = set(ids)
    for rid, cells in reqs.items():
        require(len(cells) >= 2, 'requirement needs an acceptance-index column: ' + rid)
        ids = re.findall(r'\b' + TEST_ID + r'\b', cells[-1])
        expected = {tid for tid, mapped in forward.items() if rid in mapped}
        require(expected and len(ids) == len(set(ids)) and set(ids) == expected, 'reverse mapping differs: ' + rid)
    headings = {}
    for line in acceptance.splitlines():
        match = re.match(r'^## (' + TEST_ID + r')\s+[^\w]*(.*)$', line)
        if match:
            require(match[1] not in headings, 'duplicate acceptance heading ' + match[1])
            headings[match[1]] = set(re.findall(r'REQ-\d{3}', match[2]))
    require(headings == forward, 'acceptance headings differ from inline test mappings')
    blocks = re.split(r'^## (' + TEST_ID + r')\s+[^\n]*(?:\n|$)', acceptance, flags=re.M)
    sections = dict(zip(blocks[1::2], blocks[2::2]))
    controls = table_rows(instruction, r'CTRL-\d{2}')
    referenced = set(re.findall(r'\bCTRL-\d{2}\b', instruction))
    require(referenced == set(controls), 'undefined shared control reference')
    require(all(any(cell.strip() for cell in cells) for cells in controls.values()), 'empty shared control')
    require(isinstance(cases, list), 'case plan must be a list')
    ids = [c.get('id') for c in cases if isinstance(c, dict)]
    require(len(ids) == len(cases) == len(set(ids)) and set(ids) == set(tests), 'case-plan IDs differ from acceptance tests')
    counts = {phase: 0 for phase in PHASES}
    for case in cases:
        phase = case.get('phase')
        require(phase in PHASES and case.get('backend') == PHASES[phase], 'phase/backend mismatch: ' + case['id'])
        owner = case.get('evidenceOwner')
        require(isinstance(owner, str) and bool(owner.strip()), 'evidence owner missing: ' + case['id'])
        expected_evidence = case.get('requiredEvidence')
        require(isinstance(expected_evidence, list) and expected_evidence and all(isinstance(v, str) and v.strip() for v in expected_evidence), 'required evidence missing: ' + case['id'])
        lines = [line.strip() for line in sections[case['id']].splitlines()]
        declarations = [line for line in lines if line.startswith('Phase:')]
        expected_declaration = f"Phase: {phase}. Evidence owner: {owner}. Backend: {case['backend']}."
        require(declarations == [expected_declaration], 'acceptance phase/owner/backend differs: ' + case['id'])
        evidence_lines = [line for line in lines if line.startswith('Required evidence:')]
        require(evidence_lines == ['Required evidence: ' + ' '.join(expected_evidence)], 'acceptance required evidence differs: ' + case['id'])
        counts[phase] += 1
    return {'policyVersion': POLICY, 'status': 'pass', 'requirements': len(reqs), 'scenarios': len(tests),
            'phaseCounts': counts, 'sharedControls': len(controls),
            'limit': 'Checks declared format, mappings and phase metadata; reviewers judge assertion entailment, guardrail meaning and correct phase classification. No repair, rehash, approval or runtime execution.'}
