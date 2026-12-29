"""Private host qualification with disposable, invented evidence. No client is ever run."""
from argparse import Namespace
from datetime import date
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import qualify
import readiness
from test_readiness import OBSERVATIONS, PROFILE, STUDY, ZERO


ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "scripts/qualify.py"
SAMPLE = ROOT / "software-engineering/evals/m8/example.json"
HOST = "private-marker-host"


def save(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")


class HostReview(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.folder = self.base / "private-marker-dir"
        self.folder.mkdir(mode=0o700)
        self.client = self.base / "private-marker-client"
        self.client.write_bytes(b"#!/bin/sh\ntouch executed\n")
        self.client.chmod(0o700)
        self.identity = ["--host", HOST, "--client", self.client]
        self.sheet = readiness.template(readiness.frozen(), PROFILE)
        for name, fields in OBSERVATIONS.items():
            self.sheet["checks"][name].update(fields, ref="private-marker-" + name)
            self.proof(name).write_bytes(b"private-marker-proof-" + name.encode())
        save(self.folder / "readiness.json", self.sheet)

    def proof(self, name):
        return self.folder / (name + ".proof")

    def files(self):
        return {p.relative_to(self.base): (p.lstat().st_mode, p.read_bytes() if
                p.is_file() and not p.is_symlink() else None) for p in self.base.rglob("*")}

    def cli(self, *args, code=0):
        before = self.files()
        p = subprocess.run([sys.executable, "-B", str(TOOL), *args], cwd=self.base,
                           timeout=12, capture_output=True, encoding="utf-8")
        self.assertEqual(before, self.files())
        self.assertNotIn("Traceback", p.stderr)
        self.assertNotIn("can't open file", p.stderr)
        self.assertEqual(p.returncode, code, p.stderr)
        self.assertNotIn("private-marker", p.stderr)
        if code == 2:
            self.assertEqual(p.stdout, "")
            return p.stderr
        self.assertEqual(p.stderr, "")
        if args[0] == "check":
            self.assertNotIn("private-marker", p.stdout)
            self.assertNotIn(hashlib.sha256(self.client.read_bytes()).hexdigest(), p.stdout)
            if "--brief" in args:
                return p.stdout
            report = json.loads(p.stdout)
            self.assertEqual(report["study_id"], STUDY)
            self.assertEqual(report["authorization"], ZERO)
            self.assertIs(report["collection_allowed"], False)
            self.assertEqual(report["observations"], 0)
            return report
        return json.loads(p.stdout)

    def review(self):
        data = self.cli("template", self.folder, *self.identity)
        data.update(reviewer_id="private-marker-reviewer", reviewed_on="2026-01-01",
                    valid_through="2099-01-01")
        for section in data["sections"].values():
            section["finding"] = "SUPPORTED"
        self.save_review(data)
        return data

    def save_review(self, data):
        save(self.folder / "review.json", data)

    def check(self, code=1):
        return self.cli("check", self.folder, *self.identity, "--profile", *PROFILE, code=code)

    def test_no_records_withhold_every_claim(self):
        result = self.cli("check", code=1)
        self.assertEqual(result["status"], "NOT_VERIFIED")
        self.assertEqual(set(result["checks"]), {"scope", *OBSERVATIONS})
        self.assertTrue(all(c["status"] == "NOT_VERIFIED" for c in result["checks"].values()))
        self.assertIn("No participant runs", self.cli("check", "--brief", code=1))

    def test_template_measures_bytes_and_leaves_all_judgments_unknown(self):
        record = self.cli("template", self.folder, *self.identity)
        self.assertEqual(record["client_sha256"], hashlib.sha256(self.client.read_bytes()).hexdigest())
        self.assertEqual(record["study_id"], STUDY)
        self.assertEqual(record["host_id"], HOST)
        self.assertFalse(record["synthetic"])
        self.assertIsNone(record["reviewed_on"])
        self.assertIsNone(record["valid_through"])
        self.assertIsNone(record["reviewer_id"])
        self.assertEqual(set(record["sections"]), set(OBSERVATIONS))
        for row in record["sections"].values():
            self.assertIsNone(row["finding"])
            self.assertRegex(row["binding"], "^[a-f0-9]{64}$")
        self.save_review(record)
        out = self.check()
        self.assertEqual(out["m8_status"], "REVIEW")
        self.assertEqual(out["status"], "NOT_VERIFIED")
        self.assertEqual(out["client_status"], "MATCHED")

    def test_complete_matching_evidence_never_grants_collection(self):
        self.review()
        out = self.check(code=0)
        self.assertEqual(out["status"], "EVIDENCE_MATCHED")
        self.assertTrue(all(c["status"] == "MATCHED" for c in out["checks"].values()))
        self.assertEqual(self.cli("check", self.folder, *self.identity, code=1)["status"], "NOT_VERIFIED")
        self.assertEqual(self.cli("check", self.folder, "--profile", *PROFILE, code=1)["status"], "NOT_VERIFIED")

    def test_missing_review_and_proof_are_distinct_from_changed_bytes(self):
        self.assertEqual(self.check()["status"], "NOT_VERIFIED")
        self.review()
        self.proof("cost").unlink()
        out = self.check()
        self.assertEqual(out["status"], "NOT_VERIFIED")
        self.assertIn("proof", out["checks"]["cost"]["missing"])
        self.proof("cost").write_bytes(b"replacement")
        out = self.check()
        self.assertEqual(out["status"], "BLOCKED")
        self.assertIn("proof_binding", out["checks"]["cost"]["conflicts"])

    def test_current_host_client_and_profile_are_checked_independently(self):
        self.review()
        profile = ["--profile", *PROFILE]
        for args, name in [
            (["--host", "another", "--client", self.client, *profile], "scope"),
            ([*self.identity, "--profile", PROFILE[0], "other", PROFILE[2]], "configuration"),
        ]:
            out = self.cli("check", self.folder, *args, code=1)
            self.assertEqual(out["checks"][name]["status"], "BLOCKED")
            self.assertEqual(out["checks"]["grading"]["status"], "NOT_VERIFIED")
            self.assertIn("current_scope", out["checks"]["grading"]["missing"])
        self.client.write_bytes(b"new client")
        out = self.check()
        self.assertEqual(out["client_status"], "BLOCKED")
        self.assertEqual(out["status"], "BLOCKED")
        self.assertFalse(any(row["status"] == "MATCHED" for row in out["checks"].values()))

    def test_changed_m8_records_revoke_the_review_even_when_m8_still_says_review(self):
        self.review()
        self.sheet["checks"]["retention"]["store_id"] = "different-store"
        save(self.folder / "readiness.json", self.sheet)
        out = self.check()
        self.assertEqual(out["m8_status"], "REVIEW")
        self.assertEqual(out["status"], "BLOCKED")
        self.assertIn("record_id", out["checks"]["scope"]["conflicts"])
        self.assertEqual(out["checks"]["retention"]["status"], "NOT_VERIFIED")

    def test_expired_support_does_not_hide_rejection_or_unknowns(self):
        record = self.review()
        record.update(reviewed_on="2000-01-01", valid_through="2001-02-03")
        self.save_review(record)
        self.assertEqual(self.check()["status"], "NOT_VERIFIED")
        record["sections"]["isolation"]["finding"] = "CONTRADICTED"
        record["sections"]["grading"]["finding"] = "INCONCLUSIVE"
        self.save_review(record)
        out = self.check()
        self.assertEqual(out["status"], "BLOCKED")
        self.assertIn("finding", out["checks"]["isolation"]["conflicts"])
        self.assertIn("finding", out["checks"]["grading"]["missing"])
        self.assertIn("current_review", out["checks"]["scope"]["missing"])
        brief = self.cli("check", self.folder, *self.identity, "--profile", *PROFILE, "--brief", code=1)
        self.assertLess(brief.index("isolation | BLOCKED"), brief.index("scope | NOT_VERIFIED"))

    def test_m8_conflicts_and_missing_controls_survive_positive_findings(self):
        self.sheet["checks"]["isolation"]["tools"] = True
        self.sheet["checks"]["cost"]["allowance_confirmed"] = None
        self.sheet["checks"]["grading"]["grader_id"] = "person-1"
        save(self.folder / "readiness.json", self.sheet)
        self.review()
        out = self.check()
        self.assertEqual(out["status"], "BLOCKED")
        self.assertIn("tools", out["checks"]["isolation"]["conflicts"])
        self.assertIn("allowance_confirmed", out["checks"]["cost"]["missing"])
        self.assertIn("author_id", out["checks"]["grading"]["conflicts"])

    def test_synthetic_m8_can_only_exercise_the_format(self):
        self.sheet = json.loads(SAMPLE.read_bytes())
        save(self.folder / "readiness.json", self.sheet)
        record = self.review()
        result = self.cli("check", self.folder, *self.identity)
        self.assertTrue(result["synthetic"])
        self.assertEqual(result["status"], "EXAMPLE_ONLY")
        record["synthetic"] = False
        self.save_review(record)
        out = self.cli("check", self.folder, *self.identity, code=1)
        self.assertEqual(out["status"], "BLOCKED")
        self.assertTrue(out["synthetic"])

    def test_permission_arguments_and_extra_data_are_rejected(self):
        for args in [("run",), ("schedule",), ("grade",), ("approve",), ("check", "--start"),
                     ("check", self.folder, "--allow"), ("check", self.folder, *self.identity, *self.identity),
                     ("check", self.folder, "--profile", *PROFILE, "--profile", *PROFILE),
                     ("check", self.folder, self.client)]:
            with self.subTest(args=args):
                self.cli(*args, code=2)
        data = self.review()
        for key, value in [("collection_allowed", True), ("authorized", True), ("runs", []),
                           ("status", "PASS"), ("private-marker", "private-marker")]:
            self.save_review(dict(data, **{key: value}))
            self.check(code=2)

    def test_symlinks_hard_links_non_files_and_insecure_storage_are_refused(self):
        self.review()
        self.folder.chmod(0o755)
        self.check(code=2)
        self.folder.chmod(0o700)
        link = self.base / "private-marker-link"
        link.symlink_to(self.folder)
        self.cli("check", link, *self.identity, code=2)
        link.unlink()
        link.symlink_to(link)
        self.cli("check", link, *self.identity, code=2)
        link.unlink()
        link.symlink_to(self.client)
        self.cli("template", self.folder, "--host", HOST, "--client", link, code=2)
        for slot in ("usage.proof", "review.json", "readiness.json"):
            path = self.folder / slot
            original = self.base / slot
            path.rename(original)
            path.symlink_to(original)
            self.check(code=2)
            path.unlink()
            os.link(original, path)
            self.check(code=2)
            path.unlink()
            path.mkdir()
            self.check(code=2)
            path.rmdir()
            original.rename(path)

    def test_bad_dates_ids_findings_and_duplicate_keys_are_rejected(self):
        data = self.review()
        for key, value in [("reviewed_on", "2026-02-29"), ("reviewed_on", "20261201"),
                           ("valid_through", "2000-01-01"), ("reviewer_id", "null"),
                           ("reviewer_id", "private-marker/unknown"), ("synthetic", 0),
                           ("client_sha256", "not-a-hash"), ("version", "m9-future")]:
            with self.subTest(key=key, value=value):
                self.save_review(dict(data, **{key: value}))
                self.check(code=2)
        for value in (True, "PASS", "APPROVED", "private-marker"):
            data["sections"]["cost"]["finding"] = value
            self.save_review(data)
            self.check(code=2)
        (self.folder / "review.json").write_bytes(b'{"id":1,"id":2}')
        self.check(code=2)

    def test_section_receipt_cannot_move_to_another_section_or_host(self):
        data = self.review()
        data["sections"]["cost"] = data["sections"]["usage"]
        self.save_review(data)
        self.assertEqual(self.check()["checks"]["cost"]["status"], "BLOCKED")
        data = self.review()
        data["host_id"] = "replacement"
        self.save_review(data)
        out = self.cli("check", self.folder, "--host", "replacement", "--client", self.client,
                       "--profile", *PROFILE, code=1)
        self.assertEqual(out["status"], "BLOCKED")

    def test_a_new_proof_requires_a_new_review(self):
        path = self.proof("cost")
        path.unlink()
        row = self.review()["sections"]["cost"]
        self.assertIsNone(row["binding"])
        path.write_bytes(b"new evidence")
        out = self.check()
        self.assertEqual(out["status"], "NOT_VERIFIED")
        self.assertIn("proof_binding", out["checks"]["cost"]["missing"])

    def test_missing_synthetic_source_is_still_synthetic_and_not_a_conflict(self):
        save(self.folder / "readiness.json", json.loads(SAMPLE.read_bytes()))
        data = self.review()
        data["reviewer_id"] = "sample-m8-reviewer"
        self.save_review(data)
        (self.folder / "readiness.json").unlink()
        out = self.check()
        self.assertTrue(out["synthetic"])
        self.assertEqual(out["status"], "NOT_VERIFIED")
        self.assertIn("record_id", out["checks"]["scope"]["missing"])

    def test_whitespace_and_empty_proofs_do_not_count(self):
        self.proof("configuration").write_bytes(b" \n\t")
        self.proof("isolation").write_bytes(b"")
        self.proof("cost").write_bytes(b"\xef\xbb\xbf\r\n")
        self.proof("usage").write_bytes("\u3000\u00a0\n".encode())
        self.proof("procedure").write_bytes(b"\x00")
        self.review()
        out = self.check()
        self.assertEqual(out["status"], "NOT_VERIFIED")
        for name in ("configuration", "isolation", "cost", "usage", "procedure"):
            self.assertIn("proof", out["checks"][name]["missing"])

    def test_m8_and_m9_binding_errors_have_distinct_names(self):
        self.sheet["checks"]["usage"]["binding"] = None
        save(self.folder / "readiness.json", self.sheet)
        self.proof("usage").unlink()
        data = self.review()
        data["host_id"] = "sample-m8-another-host"
        self.save_review(data)
        checks = self.check()["checks"]
        self.assertEqual(checks["scope"]["conflicts"].count("host_id"), 1)
        self.assertCountEqual(checks["usage"]["missing"], ["binding", "proof", "proof_binding"])

    def test_project_directory_alias_is_also_refused(self):
        alias = self.base.with_name(self.base.name.upper())
        if not alias.exists():
            alias = self.base / "directory-alias"
            alias.symlink_to(self.base)
        self.assertTrue(alias.samefile(self.base))
        with patch.object(qualify, "ROOT", alias), self.assertRaises(ValueError):
            qualify.private_folder(self.folder)

    def test_non_executable_client_cannot_match_even_with_identical_contents(self):
        self.review()
        self.client.chmod(0o600)
        self.check(code=2)

    def test_valid_utf8_proof_is_bound_to_original_bytes_and_invalid_text_is_private(self):
        path = self.proof("usage")
        raw = "用量记录".encode()
        path.write_bytes(b"\xef\xbb\xbf" + raw)
        self.review()
        self.assertEqual(self.check(code=0)["status"], "EVIDENCE_MATCHED")
        path.write_bytes(raw)
        self.assertEqual(self.check()["status"], "BLOCKED")
        path.write_bytes(b"\xffprivate-marker")
        self.check(code=2)

    def test_changed_proof_during_review_stops_the_check(self):
        self.review()
        args = Namespace(action="check", folder=self.folder, host=[HOST], client=[self.client],
                         profile=[PROFILE])
        read = qualify.local_file

        def race(path, **kwargs):
            value = read(path, **kwargs)
            if path.name == "review.json":
                self.proof("configuration").write_bytes(b"changed after reading")
            return value

        with patch.object(qualify, "local_file", race), self.assertRaises(ValueError):
            qualify.inspect(args)

    def test_review_window_is_inclusive_and_future_review_is_blocked(self):
        record = self.review()
        current = {k: record[k] for k in qualify.HEADER}
        record.update(reviewed_on="2026-03-02", valid_through="2026-03-03")
        self.assertEqual(qualify.scope(current, record, date(2026, 3, 1))["status"], "BLOCKED")
        for day in (2, 3):
            self.assertEqual(qualify.scope(current, record, date(2026, 3, day))["status"], "MATCHED")
        self.assertEqual(qualify.scope(current, record, date(2026, 3, 4))["status"], "NOT_VERIFIED")

    def test_reject_project_storage_oversized_evidence_and_special_files(self):
        with patch.object(qualify, "ROOT", self.base.resolve()), self.assertRaises(ValueError):
            qualify.private_folder(self.folder)
        self.proof("usage").write_bytes(b"x" * 2_000_001)
        self.check(code=2)
        self.proof("usage").unlink()
        os.mkfifo(self.proof("usage"))
        self.check(code=2)

    def test_verify_m7_before_access_to_private_storage(self):
        altered = readiness.frozen()
        altered["check"]["authorization"]["scheduling"] = True
        for command in ("check", "template"):
            with patch.object(readiness.study, "build", return_value=altered), \
                    patch.object(qualify, "private_folder", side_effect=AssertionError), \
                    self.assertRaises(ValueError):
                qualify.inspect(Namespace(action=command, folder=self.folder))

    def test_guide_links_to_the_checklist_and_frozen_source(self):
        from check_m1a import links
        targets = links(ROOT, ROOT / "software-engineering/evals/m9/README.md", portable=False)
        for target in ("../m8/README.md", "../m7/README.md", "../../../scripts/qualify.py"):
            self.assertIn(target, targets)


if __name__ == "__main__":
    unittest.main()
