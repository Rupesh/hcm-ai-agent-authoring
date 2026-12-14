"""Public, deliberately constrained output format for the first authoring smoke task."""
import hashlib
import json
from pathlib import Path

FIELDS = ["audience", "population", "action", "period", "status", "cancelled", "display_limit",
          "order", "empty_result", "source_failure", "privacy", "execution", "approval", "builder"]
ROLES = {"requirements": "requirements.md", "workflow-spec": "workflow-spec.md",
         "build-prompt": "build-prompt.md", "acceptance-tests": "acceptance-tests.md",
         "business-review": "business-review.md", "builder-obligations": "builder-obligations.md"}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def refresh(case):
    """Refresh only fixture subject fingerprints, never approvals or expected facts."""
    case = Path(case)
    p = case / "readiness.json"
    value = json.loads(p.read_text(encoding="utf-8"))
    value["instructionContract"]["subjects"] = [
        {"path": name, "sha256": digest(case / name)} for name in ROLES.values()]
    p.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def render(facts, alternate=False):
    values = [facts[k]["accepted"][int(alternate) % len(facts[k]["accepted"])] for k in FIELDS]
    requirements = "# Requirements for review\n\n| ID | Field | Requirement |\n| --- | --- | --- |\n"
    requirements += "".join(f"| REQ-{i:03} | {k} | {v} |\n" for i, (k, v) in enumerate(zip(FIELDS, values), 1))
    instruction = "# Instruction for aistudio\n\n" + "".join(
        f"{k}: {v}\n" for k, v in zip(FIELDS, values))
    instruction += "\nRequirements: " + ", ".join(f"REQ-{i:03}" for i in range(1, len(FIELDS) + 1)) + "\n"
    return requirements, instruction


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("case", type=Path)
    refresh(parser.parse_args().case)
