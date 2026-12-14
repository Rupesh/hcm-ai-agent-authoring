"""Read existing LDG -> PSU -> legal employer -> configured BU associations.

Transport/authentication belong to FSCR. This adapter only orchestrates GETs;
it never invokes the Legal Entity maintenance/synchronization task.
"""
import argparse
from datetime import date, datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
BASE = "/hcmRestApi/resources/latest/"
CLIENT = "core/fusion-api/rest-api-client/scripts/fusion_rest_client.py"
RESOURCES = {"legislativeDataGroupsLOV", "payrollStatutoryUnits",
             "legalEmployersLov", "legalEmployers"}


class DiscoveryError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise DiscoveryError(message)


def exact_one(rows, message):
    require(len(rows) == 1, message)
    return rows[0]


def literal(value):
    require(isinstance(value, str) and value.strip() and len(value) <= 240
            and not any(ord(c) < 32 for c in value), "Invalid business name")
    return "'" + value.replace("'", "''") + "'"


def identifier(value):
    require(re.fullmatch(r"[0-9]+", str(value)) is not None, "Invalid setup identifier")
    return str(value)


def links(row):
    return row.get("links", []) + row.get("@context", {}).get("links", [])


def child_link(row, name):
    matches = {l["href"] for l in links(row)
               if l.get("rel") == "child" and l.get("name") == name}
    return exact_one(list(matches), f"Missing or ambiguous child link: {name}")


def metadata(document, resource):
    return document.get("Resources", {}).get(resource, document)


def attributes(meta, required, queryable=()):
    attrs = {a["name"]: a for a in meta.get("attributes", [])}
    require(all(n in attrs for n in required), "Setup metadata is missing required fields")
    require(all(attrs.get(n, {}).get("queryable") is True for n in queryable),
            "Requested setup filter is not queryable")
    return attrs


def context_field(meta, label):
    """Resolve a stored identifier and its display companion from live metadata."""
    matches = []
    for child, detail in meta.get("children", {}).items():
        attrs = {a["name"]: a for a in detail.get("attributes", [])}
        for name, attr in attrs.items():
            if attr.get("title") == label and name + "_Display" in attrs:
                matches.append((child, name, name + "_Display"))
    return exact_one(matches, f"Missing or ambiguous EFF field: {label}")


def current(row, effective_date):
    start, end = row.get("EffectiveStartDate"), row.get("EffectiveEndDate")
    require(isinstance(start, str) and isinstance(end, str), "Missing effective boundaries")
    require(date.fromisoformat(start).isoformat() == start
            and date.fromisoformat(end).isoformat() == end, "Invalid effective boundaries")
    require(start <= effective_date <= end, "Returned setup row is outside the requested date")
    return row


def validate_path(url):
    """Reject actions, unrelated resources, encoded traversal and supplied queries."""
    parts = urlsplit(url)
    require(not parts.query and not parts.fragment and not parts.username and not parts.password,
            "Unexpected URL query, fragment or credentials")
    require(not parts.scheme or parts.scheme == "https", "HTTPS required")
    path = unquote(unquote(parts.path))
    require("\\" not in path and all(s not in (".", "..") for s in path.split("/")),
            "Invalid setup path")
    m = re.fullmatch(r"/hcmRestApi/resources/(latest|11\.13\.18\.05)/([^/]+)(.*)", path)
    require(m is not None and m[2] in RESOURCES, "Resource is outside discovery scope")
    tail = m[3]
    if tail in ("", "/describe"):
        return
    require(m[2] in {"payrollStatutoryUnits", "legalEmployers"}, "Unexpected child resource")
    envelope = m[2] + "EFF"
    require(re.fullmatch(r"/[0-9,\-]+/child/" + envelope
                         + r"(?:/[0-9,\-]+/child/[A-Za-z0-9_]+)?", tail) is not None,
            "Only returned EFF collection paths are permitted")


def evidence_directory(workspace, output, packages):
    workspace, output = workspace.resolve(), output.resolve()
    require(workspace.is_relative_to((ROOT / "project").resolve())
            and (workspace / "state.json").is_file(), "Select an existing project workspace")
    require(output.is_relative_to(workspace / "evidence")
            and output != workspace / "evidence", "Output must be a new run under workspace/evidence")
    require(not any(output.is_relative_to(p.resolve()) for p in packages), "Package writes forbidden")
    require(not output.exists(), "Use a new evidence directory for each run")
    output.mkdir(parents=True)
    return output


class FscrGet:
    def __init__(self, config, output, max_calls=250):
        self.config, self.output = config, output
        self.max_calls, self.calls = max_calls, []

    def get(self, url, query=None):
        validate_path(url)
        require(len(self.calls) < self.max_calls, "Discovery call bound reached")
        # Absolute server-returned links are also checked against the selected
        # service origin by the upstream client before any token is sent.
        cfg = self.config
        out = self.output / f"response-{len(self.calls) + 1:03d}.json"
        args = [cfg["runtimes"]["python"], cfg["packages"]["fscr"]["launcher"],
                CLIENT, url, "--properties", cfg["packages"]["fscr"]["properties"],
                "--method", "GET", "--header", "REST-Framework-Version=9",
                "--output", str(out), "--timeout", "30"]
        for key, value in (query or {}).items():
            require(key in {"q", "fields", "effectiveDate", "polymorphicType", "limit", "offset"},
                    "Unsupported discovery parameter")
            args.extend(["--query", f"{key}={value}"])
        call = {"method": "GET", "url": url, "query": query or {}, "response": out.name}
        self.calls.append(call)
        # Do not echo service bodies, OAuth messages or credentials into chat.
        result = subprocess.run(args, capture_output=True, text=True, timeout=180)
        call["exitCode"] = result.returncode
        require(result.returncode == 0 and out.is_file(),
                f"FSCR read failed; owning package authentication/access recovery required ({out.name})")
        document = json.loads(out.read_text(encoding="utf-8-sig"))
        call["sha256"] = hashlib.sha256(out.read_bytes()).hexdigest()
        return document


class Discovery:
    def __init__(self, transport, effective_date, max_pages=20):
        self.transport, self.effective_date, self.max_pages = transport, effective_date, max_pages
        self.cache = {}

    def describe(self, resource, category=None):
        key = (resource, category)
        if key not in self.cache:
            query = {} if category is None else {
                "polymorphicType": f"{resource}.{resource}EFF:{category}"}
            self.cache[key] = metadata(self.transport.get(BASE + resource + "/describe", query), resource)
        return self.cache[key]

    def collection(self, url, query=None):
        rows, offset, fingerprints = [], 0, set()
        for _ in range(self.max_pages):
            page = self.transport.get(url, {**(query or {}), "limit": 100, "offset": offset})
            require(isinstance(page.get("items"), list) and type(page.get("hasMore")) is bool,
                    "Incomplete collection contract")
            items = page["items"]
            require(page.get("offset") == offset and page.get("count") == len(items),
                    "Collection offset/count mismatch")
            fingerprint = json.dumps(items, sort_keys=True)
            require(not items or fingerprint not in fingerprints, "Repeated collection page")
            fingerprints.add(fingerprint)
            rows.extend(items)
            if not page["hasMore"]:
                return rows
            require(items, "Empty page with hasMore=true")
            offset += len(items)
        raise DiscoveryError("Pagination bound reached; result is incomplete")

    def eff_rows(self, resource, root, label):
        category = root.get("CategoryCode")
        require(isinstance(category, str) and re.fullmatch(r"[A-Za-z0-9_]+", category),
                "Missing or invalid EFF category")
        meta = self.describe(resource, category)
        context, stored, display = context_field(meta, label)
        envelopes = self.collection(child_link(root, resource + "EFF"))
        envelope = exact_one([current(e, self.effective_date) for e in envelopes],
                             "Missing or ambiguous current EFF envelope")
        require(envelope.get("CategoryCode") == category, "EFF category mismatch")
        rows = self.collection(child_link(envelope, context))
        for row in rows:
            current(row, self.effective_date)
            require(str(row.get("OrganizationId")) == str(root["OrganizationId"]),
                    "EFF organization mismatch")
        return rows, stored, display

    def run(self, ldg_name):
        attributes(self.describe("legislativeDataGroupsLOV"),
                   ["Name", "LegislativeDataGroupId", "LegislationCode"], ["Name"])
        ldg = exact_one(self.collection(BASE + "legislativeDataGroupsLOV",
                       {"q": "Name=" + literal(ldg_name)}), "LDG must resolve to one exact record")
        require(ldg.get("Name") == ldg_name, "LDG name mismatch")
        ldg_id = identifier(ldg.get("LegislativeDataGroupId"))
        code = ldg.get("LegislationCode")
        require(isinstance(code, str) and re.fullmatch(r"[A-Z]{2}", code), "Invalid LDG legislation code")
        attributes(self.describe("payrollStatutoryUnits"),
                   ["OrganizationId", "CategoryCode", "Name", "LegislationCode"], ["LegislationCode"])
        attributes(self.describe("legalEmployersLov"),
                   ["OrganizationId", "Name", "PayrollStatutoryUnitId"], ["PayrollStatutoryUnitId"])
        attributes(self.describe("legalEmployers"),
                   ["OrganizationId", "CategoryCode", "Name"], ["OrganizationId"])
        psus = self.collection(BASE + "payrollStatutoryUnits", {
            "q": "LegislationCode=" + literal(code), "effectiveDate": self.effective_date})
        memberships, employers, units, unconfigured = [], [], {}, []
        for psu in psus:
            current(psu, self.effective_date)
            psu_id = identifier(psu.get("OrganizationId"))
            require(psu.get("LegislationCode") == code, "PSU legislation mismatch")
            rows, stored, _ = self.eff_rows("payrollStatutoryUnits", psu, "Associated Legislative Data Group")
            require(len(rows) <= 1, "Ambiguous PSU LDG association")
            if not rows or rows[0].get(stored) is None:
                unconfigured.append({"payrollStatutoryUnit": psu["Name"], "reason": "No LDG association returned"})
                continue
            if identifier(rows[0][stored]) != ldg_id:
                continue
            memberships.append({"name": psu["Name"], "id": psu_id})
            les = self.collection(BASE + "legalEmployersLov", {
                "q": "PayrollStatutoryUnitId=" + psu_id, "effectiveDate": self.effective_date})
            for le in les:
                current(le, self.effective_date)
                require(str(le.get("PayrollStatutoryUnitId")) == psu_id, "Legal employer PSU mismatch")
                le_id = identifier(le.get("OrganizationId"))
                root = exact_one(self.collection(BASE + "legalEmployers", {
                    "q": "OrganizationId=" + le_id, "effectiveDate": self.effective_date}),
                    "Legal employer root is missing or ambiguous")
                current(root, self.effective_date)
                require(str(root.get("OrganizationId")) == le_id and root.get("Name") == le.get("Name"),
                        "Legal employer root identity mismatch")
                rows, stored, display = self.eff_rows("legalEmployers", root, "Business Unit")
                employers.append({"name": le["Name"], "payrollStatutoryUnit": psu["Name"],
                                  "associationRows": len(rows)})
                for row in rows:
                    bu_id = identifier(row.get(stored))
                    name = row.get(display)
                    require(isinstance(name, str) and name.strip(), "Missing BU display name")
                    if bu_id in units:
                        require(units[bu_id]["name"] == name, "Conflicting BU display names")
                    unit = units.setdefault(bu_id, {"id": bu_id, "name": name, "legalEmployers": []})
                    if le["Name"] not in unit["legalEmployers"]:
                        unit["legalEmployers"].append(le["Name"])
        return {"ldg": {"name": ldg["Name"], "id": ldg_id, "legislationCode": code},
                "effectiveDate": self.effective_date, "payrollStatutoryUnits": memberships,
                "legalEmployers": employers, "businessUnits": sorted(units.values(), key=lambda u: u["name"]),
                "unconfiguredPsuAssociations": unconfigured,
                "status": "configured_associations_found" if units else "no_configured_associations_returned",
                "completeForVisibleConfiguredAssociations": True,
                "limitations": ["Visibility is restricted to the configured FSCR identity; this is not an independent access audit.",
                                "Only existing current setup is read; no synchronization or repair is performed.",
                                "Empty optional EFF associations do not prove that no BUs or employee assignments exist."]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, default=ROOT / "project/local-setup/package-config.json")
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--ldg-name", required=True)
    parser.add_argument("--effective-date", required=True, help="Business date YYYY-MM-DD")
    args = parser.parse_args()
    transport, output, report = None, None, {}
    try:
        spec = importlib.util.spec_from_file_location("_hcm_builder_controls", ROOT / "core/builder_controls.py")
        controls = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(controls)
        controls.check_fscr_stage(args.workspace)
        require(date.fromisoformat(args.effective_date).isoformat() == args.effective_date, "Use ISO business date")
        literal(args.ldg_name)
        cfg = json.loads(args.registry.read_text(encoding="utf-8-sig"))
        output = evidence_directory(args.workspace, args.output,
                                    [Path(p["root"]) for p in cfg["packages"].values()])
        transport = FscrGet(cfg, output)
        report = {"route": "hcm-authoring.organization-discovery.v1", "environment": cfg["environment"],
                  "profile": cfg["packages"]["fscr"]["profile"], "requestedLdg": args.ldg_name,
                  "effectiveDate": args.effective_date,
                  "startedAtUtc": datetime.now(timezone.utc).isoformat()}
        report.update(Discovery(transport, args.effective_date).run(args.ldg_name))
    except (DiscoveryError, OSError, ValueError, TypeError, KeyError, AttributeError, subprocess.TimeoutExpired) as exc:
        report.update(status="incomplete", completeForVisibleConfiguredAssociations=False,
                      error=str(exc) if isinstance(exc, DiscoveryError) else type(exc).__name__)
    finally:
        if output:
            report["completedAtUtc"] = datetime.now(timezone.utc).isoformat()
            report["calls"] = transport.calls if transport else []
            (output / "result.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("status", "businessUnits", "error") if k in report}, indent=2))
    return 2 if report.get("status") == "incomplete" else 0


if __name__ == "__main__":
    sys.exit(main())
