"""Regressions for AR-01 through AR-04; synthetic files, no service calls."""
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
import test_readiness as fixtures

G = fixtures.gate


class FaultRegressionTests(unittest.TestCase):
    def setUp(self):
        self.fixture = fixtures.ReadinessTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.root = self.fixture.root
        self.target = self.root / "handoff/export.md"

    def assert_no_publication(self):
        self.assertFalse(self.target.exists())
        if self.target.parent.exists():
            self.assertEqual(list(self.target.parent.glob(".export-*.tmp")), [])

    def test_document_role_permutation_requires_new_approval(self):
        f = self.fixture
        (self.root / "builder.md").write_text("| REQ-001 | Never reviewed as instruction |", encoding="utf-8")
        f.refresh()
        fixtures.rubric_stub.attach(self.root,f.manifest)  # New explicit synthetic evidence for revised subjects.
        f.manifest["review"]["subjectDigest"] = G.subject_digest(f.manifest)
        f.save()
        self.assertEqual(G.assess(self.root)["marker"], "INSTRUCTION_COMPLETE")
        a = f.state["artifacts"]
        a["build-prompt"], a["builder-obligations"] = a["builder-obligations"], a["build-prompt"]
        f.save()
        self.assertNotEqual(G.assess(self.root)["marker"], "INSTRUCTION_COMPLETE")
        G.export(self.root, self.target)
        self.assert_no_publication()
        # Updating the declared mapping alone cannot reuse the old approval.
        f.refresh()
        self.assertNotEqual(G.assess(self.root)["marker"], "INSTRUCTION_COMPLETE")
        G.export(self.root, self.target)
        self.assert_no_publication()

    def test_instruction_changes_after_assessment_abort_export(self):
        original = G.assess
        def edit(*args, **kwargs):
            result = original(*args, **kwargs)
            (self.root / "instruction.md").write_text("Unapproved concurrent revision", encoding="utf-8")
            return result
        with patch.object(G, "assess", side_effect=edit):
            with self.assertRaises(G.RevisionConflict):
                G.export(self.root, self.target)
        self.assert_no_publication()

    def test_state_changes_after_assessment_abort_export(self):
        original = G.assess
        def edit(*args, **kwargs):
            result = original(*args, **kwargs)
            (self.root / "state.json").write_text("{}", encoding="utf-8")
            return result
        with patch.object(G, "assess", side_effect=edit):
            with self.assertRaises(G.RevisionConflict):
                G.export(self.root, self.target)
        self.assert_no_publication()

    def test_change_at_publish_can_only_export_approved_snapshot(self):
        approved = (self.root / "instruction.md").read_bytes()
        publish = G._publish_no_clobber
        def edit_then_publish(staged, target):
            (self.root / "instruction.md").write_text("Later unrelated revision", encoding="utf-8")
            publish(staged, target)
        with patch.object(G, "_publish_no_clobber", side_effect=edit_then_publish):
            result = G.export(self.root, self.target)
        self.assertEqual(self.target.read_bytes(), approved)
        self.assertEqual(result["receipt"]["contentSha256"], hashlib.sha256(approved).hexdigest())
        self.assertEqual(result["receipt"]["approvedSubjectDigest"], self.fixture.manifest["review"]["subjectDigest"])
        self.assertEqual(result["publicationState"], "committed")

    def test_directory_alias_retarget_never_selects_unapproved_bytes(self):
        version_a, version_b = self.root / "version-a", self.root / "version-b"
        version_a.mkdir(); version_b.mkdir()
        approved = (self.root / "instruction.md").read_bytes()
        (version_a / "instruction.md").write_bytes(approved)
        (version_b / "instruction.md").write_text("Never approved concurrent content", encoding="utf-8")
        alias = self.root / "current"
        def remove_alias():
            self.assertEqual(alias.parent.resolve(), self.root.resolve())
            if alias.is_symlink():
                alias.unlink()
            elif hasattr(alias, "is_junction") and alias.is_junction():
                os.rmdir(alias)  # Remove the verified reparse point only, never its target.
        def create_alias(target):
            self.assertTrue(target.resolve().is_relative_to(self.root.resolve()))
            if os.name == "nt":
                result = subprocess.run(["cmd", "/c", "mklink", "/J", str(alias), str(target)], capture_output=True, timeout=10)
                if result.returncode:
                    self.skipTest("Temporary directory junction unavailable")
            else:
                alias.symlink_to(target, target_is_directory=True)
        create_alias(version_a)
        self.addCleanup(remove_alias)
        self.fixture.state["artifacts"]["build-prompt"] = "current/instruction.md"
        self.fixture.refresh()
        fixtures.rubric_stub.attach(self.root,self.fixture.manifest)  # Review this synthetic alias baseline before approving it.
        self.fixture.manifest["review"]["subjectDigest"] = G.subject_digest(self.fixture.manifest)
        self.fixture.save()
        self.assertTrue(G.assess(self.root)["ready"])
        original, count = G.Snapshot.assert_current, [0]
        def retarget(snapshot):
            original(snapshot)
            count[0] += 1
            if count[0] == 1:
                remove_alias(); create_alias(version_b)
        with patch.object(G.Snapshot, "assert_current", retarget):
            result = G.export(self.root, self.target)
        self.assertEqual(self.target.read_bytes(), approved)
        self.assertEqual(result["receipt"]["contentSha256"], hashlib.sha256(approved).hexdigest())
        self.assertNotEqual(self.target.read_bytes(), (alias / "instruction.md").read_bytes())

    def test_sealed_snapshot_cannot_add_new_files(self):
        snapshot = G.Snapshot(self.root)
        self.assertTrue(G.assess(self.root, _snapshot=snapshot)["ready"])
        extra = self.root / "never-reviewed.md"; extra.write_text("Unapproved", encoding="utf-8")
        with self.assertRaises(G.RevisionConflict):
            snapshot.read(extra)

    def test_approval_evidence_change_or_rehash_requires_technical_reapproval(self):
        self.fixture.approve_build()
        self.assertTrue(G.assess(self.root, "build")["ready"])
        evidence = self.root / "technical-review.md"
        evidence.write_text("Technical reviewer rejected the build", encoding="utf-8")
        self.assertFalse(G.assess(self.root, "build")["ready"])
        self.assertTrue(G.assess(self.root)["ready"])
        self.fixture.manifest["buildContract"]["reviewEvidence"]["sha256"] = hashlib.sha256(evidence.read_bytes()).hexdigest()
        self.fixture.save()
        self.assertFalse(G.assess(self.root, "build")["ready"])

    def test_windows_concurrent_parent_resolution_remains_stable(self):
        for i in range(8):
            target = self.root / "handoff" / str(i) / "export.md"
            def run():
                try:
                    return G.export(self.root, target)["publicationState"]
                except FileExistsError:
                    return "collision"
            with ThreadPoolExecutor(max_workers=2) as pool:
                self.assertCountEqual(list(pool.map(lambda _: run(), range(2))), ["committed", "collision"])
            self.assertEqual(target.read_bytes(), (self.root / "instruction.md").read_bytes())

    def test_source_read_failure_creates_no_final_and_can_retry(self):
        original = Path.read_bytes
        def read(path):
            if path.resolve() == (self.root / "instruction.md").resolve():
                raise OSError("Synthetic read failure")
            return original(path)
        with patch.object(Path, "read_bytes", read):
            self.assertFalse(G.export(self.root, self.target)["ready"])
        self.assert_no_publication()
        self.assertTrue(G.export(self.root, self.target)["ready"])

    def test_partial_stage_write_and_fsync_failure_leave_no_final(self):
        def partial(stream, data):
            stream.write(data[:2])
            raise OSError("Synthetic partial staging write")
        for failure in (partial, OSError("Synthetic write failure")):
            with patch.object(G, "_write_staged", side_effect=failure):
                with self.assertRaises(OSError):
                    G.export(self.root, self.target)
            self.assert_no_publication()
        with patch.object(G.os, "fsync", side_effect=OSError("Synthetic flush failure")):
            with self.assertRaises(OSError):
                G.export(self.root, self.target)
        self.assert_no_publication()
        self.assertTrue(G.export(self.root, self.target)["ready"])

    def test_short_write_is_rejected(self):
        class ShortWriter:
            def write(self, data):
                return len(data) - 1
        with self.assertRaises(OSError):
            G._write_staged(ShortWriter(), b"test")

    def test_collision_is_atomic_and_no_overwrite(self):
        def run():
            try:
                return G.export(self.root, self.target)["publicationState"]
            except FileExistsError:
                return "collision"
        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(lambda _: run(), range(2)))
        self.assertCountEqual(outcomes, ["committed", "collision"])
        self.assertEqual(self.target.read_bytes(), (self.root / "instruction.md").read_bytes())
        self.assertEqual(list(self.target.parent.glob(".export-*.tmp")), [])

    def test_unsupported_publication_fails_closed(self):
        with patch.object(G.os, "link", side_effect=OSError("No hard-link support")):
            with self.assertRaises(OSError):
                G.export(self.root, self.target)
        self.assert_no_publication()

    def test_hard_interruption_leaves_only_unpublished_staging(self):
        script = """import importlib.util, os, sys
from pathlib import Path
spec=importlib.util.spec_from_file_location('gate',sys.argv[1])
gate=importlib.util.module_from_spec(spec);spec.loader.exec_module(gate)
gate._publish_no_clobber=lambda staged,target: os._exit(17)
gate.export(Path(sys.argv[2]),Path(sys.argv[2])/'handoff/export.md')
"""
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        result = subprocess.run([sys.executable, "-c", script, str(Path(G.__file__).resolve()), str(self.root)], env=env, capture_output=True, timeout=25)
        self.assertEqual(result.returncode, 17, result.stderr.decode(errors="replace"))
        self.assertFalse(self.target.exists())
        self.assertEqual(len(list(self.target.parent.glob(".export-*.tmp"))), 1)
        self.assertTrue(G.export(self.root, self.target)["ready"])
        # A later export never promotes or silently deletes the orphan from another run.
        self.assertEqual(len(list(self.target.parent.glob(".export-*.tmp"))), 1)

    def test_technical_scope_context_modes_versions_and_evidence_invalidate_build_only(self):
        self.fixture.approve_build()
        self.assertTrue(G.assess(self.root, "build")["ready"])
        original_state, original_manifest = copy.deepcopy(self.fixture.state), copy.deepcopy(self.fixture.manifest)
        edits = [
            lambda: self.fixture.state["buildContext"].update(environment="another-env"),
            lambda: self.fixture.state["buildContext"].update(identityScope="different identity"),
            lambda: self.fixture.state["modes"].update(artifacts="connected_build_test"),
            lambda: self.fixture.manifest["buildReview"].update(buildScope="connected execution"),
            lambda: self.fixture.manifest["buildContract"]["toolVersions"].update(aistudio="changed"),
            lambda: self.fixture.manifest["checks"]["population_binding"].update(finding="changed technical contract"),
        ]
        for edit in edits:
            self.fixture.state, self.fixture.manifest = copy.deepcopy(original_state), copy.deepcopy(original_manifest)
            edit(); self.fixture.save()
            self.assertFalse(G.assess(self.root, "build")["ready"])
            self.assertTrue(G.assess(self.root, "instruction_handoff")["ready"])
        self.fixture.state, self.fixture.manifest = original_state, original_manifest
        self.fixture.save()
        for name in ("technical.md", "build-plan.md"):
            path = self.root / name; original = path.read_bytes()
            path.write_text("Changed reviewed bytes", encoding="utf-8")
            self.assertFalse(G.assess(self.root, "build")["ready"])
            self.assertTrue(G.assess(self.root)["ready"])
            path.write_bytes(original)

    def test_refingerprinting_technical_evidence_is_not_reapproval(self):
        self.fixture.approve_build()
        (self.root / "technical.md").write_text("Changed evidence", encoding="utf-8")
        self.fixture.manifest["buildContract"]["technicalEvidence"][0]["sha256"] = hashlib.sha256((self.root / "technical.md").read_bytes()).hexdigest()
        self.fixture.save()
        self.assertFalse(G.assess(self.root, "build")["ready"])
        self.assertTrue(G.assess(self.root)["ready"])

    def test_legacy_build_digest_cannot_approve_technical_contract(self):
        self.fixture.approve_build()
        self.fixture.manifest["buildReview"]["subjectDigest"] = self.fixture.manifest["review"]["subjectDigest"]
        self.fixture.save()
        self.assertFalse(G.assess(self.root, "build")["ready"])
        self.assertTrue(G.assess(self.root)["ready"])

    def test_all_actual_build_artifacts_are_hash_checked(self):
        self.fixture.approve_build()
        artifact = self.root / "synthetic-artifact.txt"; artifact.write_text("Reviewed artifact", encoding="utf-8")
        self.fixture.manifest["buildContract"]["subjects"].append({"path": artifact.name, "sha256": hashlib.sha256(artifact.read_bytes()).hexdigest()})
        self.fixture.manifest["buildReview"]["subjectDigest"] = G.build_subject_digest(self.root, self.fixture.state, self.fixture.manifest)
        self.fixture.save()
        self.assertTrue(G.assess(self.root, "build")["ready"])
        artifact.write_text("Unreviewed artifact revision", encoding="utf-8")
        self.assertFalse(G.assess(self.root, "build")["ready"])

    def test_malformed_top_level_documents_return_structured_failure(self):
        for name in ("state.json", "readiness.json"):
            path = self.root / name; original = path.read_bytes()
            for raw in (b"[]", b"null", b"12", b'"text"', b"{", b"\xff\xfe"):
                path.write_bytes(raw)
                result = G.assess(self.root, "review")
                self.assertEqual(result["marker"], "INSTRUCTION_NEEDS_WORK")
                self.assertFalse(result["ready"])
                self.assertTrue(result["issues"])
            path.unlink()
            self.assertFalse(G.assess(self.root)["ready"])
            path.write_bytes(original)

    def test_corrupt_or_missing_profile_registry_is_structured(self):
        profile = self.root / "profiles.json"
        for value in ("[]", "null", "{", '{"schemaVersion":"1.0","profiles":[]}', '{"schemaVersion":"1.0","profiles":{"bad":{}}}'):
            profile.write_text(value, encoding="utf-8")
            with patch.object(G, "PROFILE_PATH", profile):
                self.assertEqual(G.assess(self.root, "review")["marker"], "INSTRUCTION_NEEDS_WORK")
        profile.unlink()
        with patch.object(G, "PROFILE_PATH", profile):
            self.assertFalse(G.assess(self.root)["ready"])

    def test_module_import_does_not_read_profile_registry(self):
        spec = importlib.util.spec_from_file_location("fresh_gate", G.__file__)
        module = importlib.util.module_from_spec(spec)
        with patch.object(Path, "read_text", side_effect=OSError("Registry unavailable at import")):
            spec.loader.exec_module(module)


if __name__ == "__main__":
    unittest.main()
