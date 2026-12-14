"""Offline application/outcome business-contract checks; no discovery or runtime calls."""
import re

POLICY = "experience-authoring-1.0"
BASE = {"schemaVersion", "kind", "purpose", "audience", "record_scope", "launch_context", "first_load",
        "query_behavior", "views", "actions", "communications", "accuracy", "resilience", "acceptance"}
VIEW = {"id", "purpose", "fields", "population", "display_limit", "ranking", "loading", "empty", "error", "navigation"}
ACTION = {"id", "purpose", "effect", "target", "confirmation", "policy_evidence", "validation", "success", "failure", "retry", "refresh"}
OUTCOME = {"goal", "mode", "evidence_requirements", "deliverables", "skills", "allowed_capabilities",
           "completion_evidence", "blocker_handling", "escalation", "cancellation", "resume", "limits", "prohibited_actions"}
SKILL = {"id", "purpose", "approach", "decision_rules", "validation", "evidence", "blockers", "completion"}
CAPABILITY = {"id", "purpose", "effect", "approval_policy", "policy_evidence"}
EFFECTS = {"read_only", "write", "notification"}
CASE_KINDS = {"successful_request", "missing_information", "scope_or_access_boundary", "dependency_failure",
              "empty_result", "partial_result", "recovery"}
RESILIENCE = {"empty", "partial", "access_denied", "dependency_failure", "interruption", "duplicate_prevention", "retry", "completion"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    require(isinstance(value, str) and bool(value.strip()), "Business decision text is missing")
    require(value.strip().casefold() not in {"tbd", "todo", "unknown", "not assessed", "pending", "owner-needed"}
            and not (value.strip().startswith("<") and value.strip().endswith(">")), "Business decision is an unresolved placeholder")


def shape(value, keys):
    require(isinstance(value, dict) and set(value) == keys, "Business contract has missing or unexpected fields")


def strings(values, nonempty=True):
    require(isinstance(values, list) and (not nonempty or bool(values)), "Business list is missing")
    for value in values:
        text(value)


def rows(values, keys, nonempty=False):
    require(isinstance(values, list) and (not nonempty or bool(values)), "Business row list is missing")
    ids = set()
    for row in values:
        shape(row, keys)
        identifier = row["id"]
        require(isinstance(identifier, str) and re.fullmatch(r"[a-z][a-z0-9_-]*", identifier), "Stable business item id required")
        require(identifier not in ids, "Duplicate business item id")
        ids.add(identifier)
    return values


def anchors(value):
    """Small exact policy anchors bind high-impact facts, not arbitrary narrative wording."""
    result = ["Record scope: " + value["record_scope"],
              "Metric population: " + value["accuracy"]["population_for_totals"],
              "Communications mode: " + value["communications"]["mode"]]
    for view in value["views"]:
        limit = "all" if view["display_limit"] is None else str(view["display_limit"])
        result += [f"View {view['id']} display limit: {limit}", f"View {view['id']} ranking: {view['ranking']}"]
    for action in value["actions"]:
        result += [f"Action {action['id']} effect: {action['effect']}; confirmation: {action['confirmation']}"]
    if value["kind"] == "fusion_claw":
        outcome = value["outcome"]
        result += ["Autonomy mode: " + outcome["mode"]]
        for cap in outcome["allowed_capabilities"]:
            result += [f"Capability {cap['id']} effect: {cap['effect']}"]
    result += [fact["text"] for fact in value["accuracy"]["critical_facts"]]
    return result


def assess(value, autonomous, requirement_ids, documents, check_evidence):
    expected_kind = "fusion_claw" if autonomous else "agentic_application"
    shape(value, BASE | ({"outcome"} if autonomous else set()))
    require(value["schemaVersion"] == "1.0" and value["kind"] == expected_kind,
            "Experience kind must match the selected application/outcome feature")
    for key in BASE - {"schemaVersion", "kind", "views", "actions", "communications", "accuracy", "resilience", "acceptance"}:
        text(value[key])
    for view in rows(value["views"], VIEW, nonempty=not autonomous):
        for key in VIEW - {"fields", "display_limit"}:
            text(view[key])
        strings(view["fields"])
        limit = view["display_limit"]
        require(limit is None or type(limit) is int and limit > 0, "Display limit must be a positive integer or explicit null for all")
    for action in rows(value["actions"], ACTION):
        for key in ACTION - {"policy_evidence"}:
            text(action[key])
        require(action["effect"] in EFFECTS, "Invalid action effect")
        require(action["confirmation"] in {"required", "not_required"}, "Resolve confirmation as a business decision")
        check_evidence(action["policy_evidence"])
    comm = value["communications"]
    shape(comm, {"mode", "recipients", "confirmation", "recovery"})
    require(comm["mode"] in {"none", "draft_only", "send"}, "Explicit communication mode required")
    for key in ("recipients", "confirmation", "recovery"):
        text(comm[key])
    notifications = any(a["effect"] == "notification" for a in value["actions"])
    require(notifications == (comm["mode"] == "send"), "Sending must have an explicit notification action and communication policy")
    acc = value["accuracy"]
    shape(acc, {"population_for_totals", "calculation_rules", "missing_values", "critical_facts"})
    for key in ("population_for_totals", "calculation_rules", "missing_values"):
        text(acc[key])
    for fact in rows(acc["critical_facts"], {"id", "text", "requirement_ids"}, nonempty=True):
        text(fact["text"])
        strings(fact["requirement_ids"])
        require(set(fact["requirement_ids"]) <= requirement_ids, "Critical fact references an unknown requirement")
    shape(value["resilience"], RESILIENCE)
    for decision in value["resilience"].values():
        text(decision)
    cases = rows(value["acceptance"], {"id", "kind", "requirement_ids", "scenario", "expected"}, nonempty=True)
    kinds, covered = set(), set()
    for case in cases:
        text(case["kind"])
        text(case["scenario"])
        strings(case["requirement_ids"])
        strings(case["expected"])
        require(set(case["requirement_ids"]) <= requirement_ids, "Acceptance case references an unknown requirement")
        covered.update(case["requirement_ids"])
        kinds.add(case["kind"])
    needed = set(CASE_KINDS)
    if any(a["effect"] != "read_only" for a in value["actions"]):
        needed.update({"duplicate_submission", "write_failure"})
    if any(a["confirmation"] == "required" for a in value["actions"]):
        needed.add("confirmation_rejected")
    if autonomous:
        outcome = value["outcome"]
        shape(outcome, OUTCOME)
        for key in OUTCOME - {"skills", "allowed_capabilities", "evidence_requirements", "deliverables", "prohibited_actions"}:
            text(outcome[key])
        require(outcome["mode"] in {"Research", "Full Auto"}, "Explicit Research or Full Auto business mode required")
        for key in ("evidence_requirements", "deliverables", "prohibited_actions"):
            strings(outcome[key])
        for skill in rows(outcome["skills"], SKILL, nonempty=True):
            for decision in skill.values():
                text(decision)
        caps = rows(outcome["allowed_capabilities"], CAPABILITY, nonempty=True)
        for cap in caps:
            for key in CAPABILITY - {"policy_evidence"}:
                text(cap[key])
            require(cap["effect"] in EFFECTS, "Invalid permitted capability effect")
            check_evidence(cap["policy_evidence"])
        effects = {cap["effect"] for cap in caps}
        require(all(a["effect"] in effects for a in value["actions"]),
                "Application action effect exceeds the outcome capability policy")
        require(("notification" in effects) == (comm["mode"] == "send"),
                "Outcome notification capabilities must agree with the communication policy")
        if outcome["mode"] == "Research":
            require(all(c["effect"] == "read_only" for c in caps)
                    and all(a["effect"] == "read_only" for a in value["actions"])
                    and comm["mode"] != "send", "Research contract cannot authorize writes or notification sends")
        if any(c["effect"] != "read_only" for c in caps):
            needed.update({"duplicate_submission", "write_failure"})
        needed.update({"unsupported_goal", "insufficient_evidence", "autonomy_boundary", "cancel_resume"})
    require(needed <= kinds, "Missing applicable acceptance kinds: " + ", ".join(sorted(needed - kinds)))
    require(requirement_ids <= covered, "Experience acceptance does not cover every requirement")
    for label, document in documents.items():
        for anchor in anchors(value):
            require(anchor in document, "Critical policy anchor missing or inconsistent in " + label + ": " + anchor)
    return {"policyVersion": POLICY, "kind": expected_kind, "status": "pass",
            "acceptanceKinds": sorted(kinds), "criticalAnchors": len(anchors(value)),
            "limit": "Structural completeness, explicit policy consistency and literal critical-fact checks; not independent semantic, authorization or runtime proof."}
