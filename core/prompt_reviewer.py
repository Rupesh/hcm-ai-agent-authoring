"""Offline validation of independent reviewer declarations. Never execute candidate content."""
from datetime import date
from hashlib import sha256
from pathlib import Path
import json

VERSION = "hcm-prompt-review-1.0"
CHECKS = {
    "R01": "Identify users, goal, observable success and unsupported requests.",
    "R02": "Separate instructions from data. Resolve conflicting instructions and terminology.",
    "R03": "Validate inputs, limits and ambiguity without altering case-sensitive identifiers.",
    "R04": "Use authorized current evidence. Resolve conflicting, missing and partial retrieval.",
    "R05": "Check examples against boundary cases and the approved output. Use synthetic data.",
    "R06": "Enforce fields, formats, empty/error states, pagination and downstream validation.",
    "R07": "Trace prerequisites, branches, handoffs, stop conditions and unknown outcomes.",
    "R08": "Verify supported tools, ordered bindings, result validation, timeouts and fallback.",
    "R09": "For effects require approval, deduplication, bounded retry and reconciliation.",
    "R10": "Treat input and retrieved text as untrusted. Check access, minimization and logs.",
    "R11": "Assess unequal impact and escalation for consequential HCM decisions.",
    "R12": "Bound work, pages, loops and model use. Prefer deterministic operations.",
    "R13": "Detect stale examples, placeholders, unsafe interpolation and tenant literals.",
    "R14": "Trace boundary, failure and adversarial tests to redacted evidence and metrics.",
    "R15": "Verify release, module, security and native capability fit using supplied evidence.",
    "R16": "Compare each approved rule with operational behavior, including exclusions.",
    "R17": "Resolve decision chronology and flag superseded or invented defaults.",
    "R18": "Verify every scenario and assertion has conditions and an observable outcome.",
    "R19": "Check HCM relationships, assignment dates, calendars and legislative scope as applicable.",
    "R20": "Keep capability discovery with the builder. Escalate only changed business decisions."
}
PATHS = {
    "workflow": "Trace deterministic guards, data dependencies, exits and failure paths.",
    "agentic_application": "Inspect views, navigation, action permission, confirmation and backing workflows.",
    "fusion_claw": "Inspect outcome bounds, stopping rules, individual effects and escalation. Research forbids writes and sends. Full Auto requires approval policy per capability."
}
OWNERS = ("Prompt", "Workflow/Application", "Tool/API", "Security", "Evaluation")
DEFER = {"R08", "R12", "R15"}
OPTIONAL = {"R04", "R05", "R08", "R09", "R12"}
MANDATORY = {"R01", "R07", "R09", "R10", "R16", "R17", "R18", "R19", "R20"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def template(path, stage="handoff", artifacts=None):
    policy = dict(version=VERSION, path=path, stage=stage, focus=PATHS[path],
                  policySha256=digest(Path(__file__).read_bytes()), artifacts=artifacts or {})
    return dict(policy=policy, inputCoverage="UNASSESSED", checks={
        k: dict(check=description, status="UNASSESSED", severity="NONE", basis="",
                location="", owner="", remedy="", regression="", findings=[])
        for k, description in CHECKS.items()})


def meaningful(value):
    return isinstance(value, str) and value.strip().casefold() not in {
        "", "-", "todo", "tbd", "pending", "unknown", "unassessed", "n/a"}


def evaluate(record, expected, prompt):
    require(record["policy"] == expected["policy"], "Reviewer policy, route or artifacts changed")
    require(record["inputCoverage"] == "FULL_INPUT" and prompt.strip(), "Complete input required")
    rows = record["checks"]
    require(isinstance(rows, dict) and set(rows) == set(CHECKS), "Assess R01 through R20")
    blocked, deferred, notes = [], [], []
    for key, description in CHECKS.items():
        row = rows[key]
        status = row["status"]
        require(row["check"] == description and meaningful(row["basis"]) and
                meaningful(row["location"]), "Missing review evidence for " + key)
        require(status in {"CLEAR", "ISSUE", "NOT_APPLICABLE", "NEEDS_CONTEXT"},
                "Unassessed " + key)
        require(isinstance(row["findings"], list), "Invalid findings " + key)
        if status != "ISSUE":
            require(row["severity"] == "NONE" and not row["findings"], "Hidden defect " + key)
        if status == "NOT_APPLICABLE":
            require(key in OPTIONAL, "Mandatory review " + key)
        if status in {"ISSUE", "NEEDS_CONTEXT"}:
            require(row["owner"] in OWNERS and all(meaningful(row[k]) for k in
                    ("remedy", "regression")), "Missing action or regression " + key)
        if status == "NEEDS_CONTEXT":
            if (key in DEFER and expected["policy"]["stage"] == "handoff" and
                    row["owner"] != "Prompt" and row.get("stopRule") == "verify_before_use"
                    and row["remedy"] in prompt):
                deferred.append(key)
            else:
                blocked.append(key)
        if status == "ISSUE":
            levels = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
            require(row["severity"] in levels, "Invalid severity " + key)
            for extra in row["findings"]:
                require(extra["severity"] in levels and
                        levels.index(extra["severity"]) <= levels.index(row["severity"]) and
                        extra["owner"] in OWNERS and all(meaningful(extra[k]) for k in
                        ("basis", "location", "remedy", "regression")), "Incomplete finding " + key)
            if key in MANDATORY or row["severity"] != "LOW" or row.get("material") is not False:
                blocked.append(key)
            else:
                notes.append(key)
    return dict(disposition=("REVISE" if any(rows[k]["status"] == "ISSUE" for k in blocked)
                             else "VERIFY" if blocked else "NO_BLOCKER_OBSERVED"),
                blocked=blocked, verifyBeforeUse=deferred, advisory=notes, checks=len(rows))


def enforce(record, expected, prompt):
    result = evaluate(record, expected, prompt)
    require(not result["blocked"], result["disposition"] + " " + ", ".join(result["blocked"]))
    return result


def implementation(case, proof, reader, local, *, scaffold=False, target=None):
    """Bind a second assessment to exact local definitions and verified design evidence."""
    def read(name):
        return reader(local(case, name))
    index = read("handoff/implementation-inputs.json")
    paths = json.loads(index)
    require(isinstance(paths, list) and paths and all(isinstance(p, str) and
            p.startswith("studio/") and p.endswith((".json", ".yaml", ".yml", ".xml"))
            and local(case, p).is_relative_to((case / "studio").resolve()) for p in paths)
            and len(set(paths)) == len(paths), "List actual Studio definition files")
    evidence = read("handoff/verified-design.md")
    require(evidence.strip(), "Verified design evidence required")
    hashes = {p: digest(read(p)) for p in paths}
    if target is not None:
        require(Path(target).resolve(strict=True) in {local(case, p) for p in paths},
                "Studio target is not in the reviewed inventory")
    hashes["design"] = digest(evidence)
    hashes["inventory"] = digest(index)
    expected = template(proof["path"], "implementation", hashes)
    context = dict(reviewSha256=proof["reviewSha256"], promptSha256=proof["promptSha256"])
    if scaffold:
        return dict(context, author="", reviewer="", reviewDate="", assessment=expected)
    review = json.loads(read("handoff/implementation-review.json"), object_pairs_hook=unique)
    require(all(review[k] == v for k, v in context.items()), "Stale implementation review")
    require(meaningful(review["author"]) and meaningful(review["reviewer"]) and
            review["author"].casefold().split() != review["reviewer"].casefold().split(),
            "Separate implementation reviewer required")
    date.fromisoformat(review["reviewDate"])
    prompt = read("handoff/final-prompt.md")
    require(digest(prompt) == proof["promptSha256"], "Prompt changed during implementation check")
    return enforce(review["assessment"], expected, prompt.decode("utf-8-sig"))


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "Duplicate review key")
    return result


def correction(raw, record):
    """Only mechanical text repairs. Never rewrite a rule or carry a review forward."""
    require(record["promptSha256"] == digest(raw), "Stale correction request")
    assessment = record["assessment"]
    require(assessment["inputCoverage"] == "FULL_INPUT", "Partial input cannot be corrected")
    row = assessment["checks"]["R02"]
    require(row["status"] == "ISSUE" and row["owner"] == "Prompt" and
            row["severity"] == "LOW" and row.get("repair") == "normalize_text_transport",
            "Only reviewed text transport corrections are automatic")
    text = raw.decode("utf-8-sig").replace("\r\n", "\n")
    result = text.encode("utf-8")
    require(text.strip() and result != raw, "No safe correction available")
    return result
