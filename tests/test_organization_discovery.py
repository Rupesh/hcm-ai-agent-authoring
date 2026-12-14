"""Synthetic graph tests: membership, optional mappings and fail-closed reads."""
import copy
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("organization_discovery",
    Path(__file__).resolve().parents[1] / "integrations/fscr/discover_business_units.py")
adapter = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(adapter)
DAY = "2026-11-21"


def dated(**kwargs):
    return {"EffectiveStartDate": "2000-01-01", "EffectiveEndDate": "4712-12-31", **kwargs}


def link(row, name, path):
    row["@context"] = {"links": [{"rel": "child", "name": name, "href": path}]}
    return row


def meta(*names):
    return {"attributes": [{"name": n, "queryable": True} for n in names]}


class Graph:
    """Small synthetic tenant; page size one tests server-clamped pagination."""
    def __init__(self, empty=False):
        self.calls = []
        self.empty = empty
        self.broken = None
        self.membership = "10"
        self.bu_id = "99"
        self.meta = {
            "legislativeDataGroupsLOV": meta("Name", "LegislativeDataGroupId", "LegislationCode"),
            "payrollStatutoryUnits": meta("OrganizationId", "Name", "CategoryCode", "LegislationCode"),
            "legalEmployersLov": meta("OrganizationId", "Name", "PayrollStatutoryUnitId"),
            "legalEmployers": meta("OrganizationId", "Name", "CategoryCode")}

    def get(self, url, query):
        self.calls.append((url, query))
        res = url.split("/")[4]
        if url.endswith("/describe"):
            if "polymorphicType" in query:
                label = "Associated Legislative Data Group" if res == "payrollStatutoryUnits" else "Business Unit"
                return {"children": {"VerifiedContext": {"attributes": [
                    {"name": "stored", "title": label}, {"name": "stored_Display", "title": label}]}}}
            return {"Resources": {res: self.meta[res]}}
        if res == "legislativeDataGroupsLOV":
            rows = [{"Name": "Synthetic LDG", "LegislativeDataGroupId": "10", "LegislationCode": "IN"}]
        elif res == "payrollStatutoryUnits" and "/child/" not in url:
            rows = [link(dated(OrganizationId="20", Name="Synthetic PSU", CategoryCode="PSU_IN", LegislationCode="IN"),
                         "payrollStatutoryUnitsEFF", adapter.BASE + "payrollStatutoryUnits/20,2026-11-21/child/payrollStatutoryUnitsEFF")]
        elif res == "legalEmployersLov":
            rows = [dated(OrganizationId=n, Name="Employer " + n, PayrollStatutoryUnitId="20") for n in ["30", "31"]]
        elif res == "legalEmployers" and "/child/" not in url:
            n = query["q"].split("=")[1]
            rows = [link(dated(OrganizationId=n, Name="Employer " + n, CategoryCode="LE_IN"),
                         "legalEmployersEFF", adapter.BASE + f"legalEmployers/{n},2026-11-21/child/legalEmployersEFF")]
        elif url.endswith("EFF"):
            category = "PSU_IN" if res == "payrollStatutoryUnits" else "LE_IN"
            rows = [link(dated(CategoryCode=category), "VerifiedContext", url + "/50/child/VerifiedContext")]
        elif url.endswith("VerifiedContext"):
            n = url.split("/")[5].split(",")[0]
            rows = [dated(OrganizationId=n, stored=self.membership if res == "payrollStatutoryUnits" else self.bu_id,
                          stored_Display="Synthetic LDG" if res == "payrollStatutoryUnits" else "Shared BU")]
            if self.empty and res == "legalEmployers":
                rows = []
        else:
            raise AssertionError(url)
        offset = query["offset"]
        page = {"items": copy.deepcopy(rows[offset:offset + 1]), "offset": offset,
                "count": len(rows[offset:offset + 1]), "hasMore": offset + 1 < len(rows)}
        if self.broken:
            self.broken(url, page)
        return page


class DiscoveryTests(unittest.TestCase):
    def test_paginated_shared_bu_is_deduplicated_with_provenance(self):
        graph = Graph()
        result = adapter.Discovery(graph, DAY).run("Synthetic LDG")
        self.assertEqual(result["status"], "configured_associations_found")
        self.assertEqual(result["businessUnits"], [{"id": "99", "name": "Shared BU",
                         "legalEmployers": ["Employer 30", "Employer 31"]}])
        self.assertTrue(any(q.get("offset") == 1 for _, q in graph.calls))

    def test_same_country_does_not_establish_ldg_membership(self):
        graph = Graph()
        graph.membership = "11"
        result = adapter.Discovery(graph, DAY).run("Synthetic LDG")
        self.assertEqual(result["payrollStatutoryUnits"], [])
        self.assertFalse(any("PayrollStatutoryUnitId=" in q.get("q", "") for _, q in graph.calls))

    def test_empty_optional_mapping_is_not_no_business_units(self):
        result = adapter.Discovery(Graph(empty=True), DAY).run("Synthetic LDG")
        self.assertEqual(result["status"], "no_configured_associations_returned")
        self.assertEqual(len(result["legalEmployers"]), 2)
        self.assertEqual(result["businessUnits"], [])
        self.assertTrue(any("do not prove" in s for s in result["limitations"]))

    def test_missing_metadata_fails_before_business_reads(self):
        graph = Graph()
        graph.meta["payrollStatutoryUnits"]["attributes"] = []
        with self.assertRaises(adapter.DiscoveryError):
            adapter.Discovery(graph, DAY).run("Synthetic LDG")
        self.assertFalse(any(u.endswith("/payrollStatutoryUnits") for u, _ in graph.calls))

    def test_stale_effective_row_is_rejected(self):
        graph = Graph()
        def stale(url, page):
            if url.endswith("/payrollStatutoryUnits"):
                page["items"][0]["EffectiveEndDate"] = "2020-01-01"
        graph.broken = stale
        with self.assertRaisesRegex(adapter.DiscoveryError, "outside"):
            adapter.Discovery(graph, DAY).run("Synthetic LDG")

    def test_missing_pagination_contract_is_incomplete(self):
        graph = Graph()
        graph.broken = lambda url, page: page.pop("hasMore")
        with self.assertRaises(adapter.DiscoveryError):
            adapter.Discovery(graph, DAY).run("Synthetic LDG")

    def test_mismatched_eff_identity_is_rejected(self):
        graph = Graph()
        def mismatch(url, page):
            if url.endswith("VerifiedContext"):
                page["items"][0]["OrganizationId"] = "999"
        graph.broken = mismatch
        with self.assertRaisesRegex(adapter.DiscoveryError, "organization mismatch"):
            adapter.Discovery(graph, DAY).run("Synthetic LDG")

    def test_unbounded_pagination_is_rejected(self):
        graph = Graph()
        with self.assertRaisesRegex(adapter.DiscoveryError, "Pagination bound"):
            adapter.Discovery(graph, DAY, max_pages=1).run("Synthetic LDG")

    def test_repeated_page_cannot_be_reported_complete(self):
        class Repeating:
            def get(self, url, query):
                return {"items": [{"Name": "same row"}], "offset": query["offset"],
                        "count": 1, "hasMore": True}
        with self.assertRaisesRegex(adapter.DiscoveryError, "Repeated collection"):
            adapter.Discovery(Repeating(), DAY).collection(adapter.BASE + "legalEmployers")

    def test_ambiguous_metadata_does_not_select_first(self):
        detail = {"attributes": [{"name": "bu", "title": "Business Unit"},
                                 {"name": "bu_Display", "title": "Business Unit"}]}
        with self.assertRaisesRegex(adapter.DiscoveryError, "ambiguous"):
            adapter.context_field({"children": {"a": detail, "b": detail}}, "Business Unit")

    def test_failure_is_recorded_without_exposing_service_body(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = {"runtimes": {"python": "python"}, "packages": {"fscr": {
                "launcher": "fscr-launcher", "properties": "external.properties"}}}
            client = adapter.FscrGet(cfg, Path(tmp))
            result = type("Result", (), {"returncode": 1, "stdout": "sensitive service body"})()
            with patch.object(adapter.subprocess, "run", return_value=result):
                with self.assertRaisesRegex(adapter.DiscoveryError, "FSCR read failed") as caught:
                    client.get(adapter.BASE + "legalEmployers")
            self.assertNotIn("sensitive", str(caught.exception))
            self.assertEqual(client.calls[0]["exitCode"], 1)

    def test_unsafe_paths_rejected(self):
        for path in [adapter.BASE + "workers", adapter.BASE + "legalEmployers/action/sync",
                     adapter.BASE + "legalEmployers/%252e%252e/workers", "http://example.invalid/x",
                     adapter.BASE + "legalEmployers?q=1"]:
            with self.subTest(path=path), self.assertRaises(adapter.DiscoveryError):
                adapter.validate_path(path)

    def test_transport_can_only_construct_get(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = {"runtimes": {"python": "python"}, "packages": {"fscr": {
                "launcher": "fscr-launcher", "properties": "external.properties"}}}
            client = adapter.FscrGet(cfg, Path(tmp))
            def run(args, **kwargs):
                self.assertEqual(args[args.index("--method") + 1], "GET")
                self.assertNotIn("--body", args)
                Path(args[args.index("--output") + 1]).write_text('{}')
                return type("Result", (), {"returncode": 0})()
            with patch.object(adapter.subprocess, "run", side_effect=run):
                client.get(adapter.BASE + "legalEmployers")
            with self.assertRaises(adapter.DiscoveryError):
                client.get(adapter.BASE + "legalEmployers/action/sync")

    def test_output_cannot_escape_project_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace = root / "project/customer/use-case"
            workspace.mkdir(parents=True)
            (workspace / "state.json").write_text('{}')
            with patch.object(adapter, "ROOT", root):
                with self.assertRaises(adapter.DiscoveryError):
                    adapter.evidence_directory(workspace, root / "repo/out", [root / "repo"])
                path = adapter.evidence_directory(workspace, workspace / "evidence/run", [root / "repo"])
                self.assertTrue(path.is_dir())
                with self.assertRaises(adapter.DiscoveryError):
                    adapter.evidence_directory(workspace, path, [])


if __name__ == "__main__":
    unittest.main()
