"""Readiness checks use invented metadata only. No answers, accounts or sessions."""
import copy
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "scripts/readiness.py"
SAMPLE = ROOT / "software-engineering/evals/m8/example.json"
STUDY = "adc729446f0c9a67fd04f249231f8bf385ea76cdecfbfa0246c14f4a7b39ce95"
PROFILE = ("client-17", "build-2026.03.05", "instructions-13")
ZERO = {"participant_sessions": 0, "additional_usd": 0, "integrations": False, "scheduling": False}

# Expected controls derived from M7 rather than the readiness checker.
OBSERVATIONS = {
    "configuration": dict(model="gpt-5.4", reasoning="medium", environment="codex-fresh-text-medium-v1",
                          target_available=True, fixed_build_and_settings=True),
    "usage": dict(meter_id="meter-8", per_cell_totals=True, input_and_output=True, reasoning_counted_once=True,
                  elapsed_rounded_up=True, interruptions_visible=True, seconds_per_attempt=180,
                  tokens_per_attempt=6000, stop_at_first_limit=True, unused_capacity_transfers=False),
    "isolation": dict(fresh_text_only=True, exact_prompt_only=True, tools=False, repository=False,
                      memory_or_history=False, connected_services=False, other_guidance=False),
    "cost": dict(included_only=True, allowance_confirmed=True, additional_usd=0, credits_or_resets=False,
                 paid_api=False, automatic_top_up=False, stop_on_uncertainty=True),
    "grading": dict(grader_id="person-3", author_id="person-1", allocator_id="person-2",
                    bilingual_human=True, model_judges=False, independent_of_participants=True,
                    assignments_seen=False, shuffled_masked_packets=True, independent_adjudication=True,
                    lock_before_reveal=True),
    "retention": dict(store_id="vault-17", retention_policy_id="policy-6", private_off_repo=True,
                      separate_assignment_key=True, independent_trace=True, all_starts_and_stops=True,
                      preserve_raw_evidence=True, sanitized_grader_copy=True, separate_from_m1a=True),
    "procedure": dict(frozen_order=True, attempts_per_cell=1, start_consumes_slot=True, retries=0, follow_ups=0,
                      scheduling=False, delegation=False, stop_on_incident=True)
}


class ReadinessCLI(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.path = self.folder / "opaque.json"

    def cli(self, *args, code=0):
        before = {p.name: p.read_bytes() for p in self.folder.iterdir() if p.is_file()}
        result = subprocess.run([sys.executable, "-B", str(TOOL), *args],
                                cwd=self.folder, capture_output=True, encoding="utf-8", timeout=10)
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertNotIn("can't open file", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertNotIn("DO_NOT_FORWARD", result.stdout + result.stderr)
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.folder.iterdir() if p.is_file()})
        if code == 2:
            self.assertEqual(result.stdout, "")
            return result.stderr
        self.assertEqual(result.stderr, "")
        return result.stdout if "--brief" in args else json.loads(result.stdout)

    def test_no_evidence_means_no_readiness_and_no_grant(self):
        out = self.cli("check", code=1)
        self.assertEqual(out["study_id"], STUDY)
        self.assertEqual(out["status"], "NOT_VERIFIED")
        self.assertEqual(out["authorization"], ZERO)
        self.assertFalse(out["collection_allowed"])
        self.assertEqual(set(out["checks"]), set(OBSERVATIONS))
        self.assertEqual({v["status"] for v in out["checks"].values()}, {"NOT_VERIFIED"})
        self.assertEqual(out["observations"], 0)
        brief = self.cli("check", "--brief", code=1)
        self.assertIn("NOT_VERIFIED", brief)
        self.assertIn("No participant runs", brief)
        self.assertIn("18", brief)
        self.assertLessEqual(len(brief.splitlines()), 12)
        for section in OBSERVATIONS:
            self.assertIn(section, brief)

    def test_guide_links_to_the_reviewed_freeze_and_checker(self):
        from check_m1a import links
        targets = links(ROOT, SAMPLE.with_name("README.md"), portable=False)
        self.assertIn("../m7/README.md", targets)
        self.assertIn("../../../scripts/readiness.py", targets)
        self.assertIn("example.json", targets)

    def test_template_has_no_observations_and_replays_in_a_fresh_process(self):
        blank = self.cli("template", "--profile", *PROFILE)
        self.assertEqual(blank["study_id"], STUDY)
        self.assertFalse(blank["synthetic"])
        self.assertEqual(set(blank["checks"]), set(OBSERVATIONS))
        for name, row in blank["checks"].items():
            self.assertRegex(row["binding"], r"^[0-9a-f]{64}$")
            self.assertEqual(set(row), {"ref", "binding", *OBSERVATIONS[name]})
            self.assertTrue(all(v is None for k, v in row.items() if k != "binding"))
        self.path.write_text(json.dumps(blank))
        out = self.cli("check", self.path, "--profile", *PROFILE, code=1)
        self.assertEqual(out["status"], "NOT_VERIFIED")
        self.assertEqual(out["authorization"], ZERO)

    def test_saved_synthetic_example_cannot_support_a_real_decision(self):
        out = self.cli("check", SAMPLE)
        self.assertTrue(out["synthetic"])
        self.assertEqual(out["status"], "EXAMPLE_ONLY")
        self.assertEqual(out["authorization"], ZERO)
        self.assertFalse(out["collection_allowed"])
        self.assertIn("EXAMPLE_ONLY", self.cli("check", SAMPLE, "--brief"))

    def test_brief_leads_with_the_observed_blocker_and_keeps_unknowns(self):
        record = self.cli("template")
        record["checks"]["isolation"].update(ref="DO_NOT_FORWARD", repository=True, tools=True)
        self.path.write_text(json.dumps(record))
        brief = self.cli("check", self.path, "--brief", code=1)
        self.assertLess(brief.index("isolation | BLOCKED"), brief.index("configuration | NOT_VERIFIED"))
        self.assertIn("repository", brief)
        self.assertIn("memory_or_history", brief)

    def test_cli_requires_a_current_profile_even_with_a_complete_private_sheet(self):
        sheet = self.cli("template", "--profile", *PROFILE)
        for name, expected in OBSERVATIONS.items():
            sheet["checks"][name].update(expected, ref="DO_NOT_FORWARD-" + name)
        self.path.write_text(json.dumps(sheet))
        historic = self.cli("check", self.path, code=1)
        stale = self.cli("check", self.path, "--profile", *PROFILE[:2], "changed", code=1)
        fresh = self.cli("check", self.path, "--profile", *PROFILE)
        self.assertEqual([r["status"] for r in (historic, stale, fresh)],
                         ["NOT_VERIFIED", "BLOCKED", "REVIEW"])
        self.assertFalse(fresh["collection_allowed"])
        self.assertEqual(fresh["authorization"], ZERO)
        self.assertEqual(fresh["prospective"]["attempts"], 18)
        self.assertEqual(fresh["prospective"]["tokens"], 108000)
        self.assertEqual(fresh["prospective"]["seconds"], 3240)

    def test_no_run_schedule_grading_or_authorization_interface(self):
        for args in (("run",), ("approve",), ("schedule",), ("grade",), ("check", "--start"),
                     ("check", "--allow"), ("template", "--run"), ("check", "--evidence", "T1")):
            with self.subTest(args=args):
                self.assertIn("usage:", self.cli(*args, code=2))

    def test_reject_duplicate_keys_linked_missing_and_conflicting_sources(self):
        self.cli("check", self.path, code=2)
        self.path.write_text('{"a":1,"a":2}')
        self.cli("check", self.path, code=2)
        link = self.folder / "link"
        self.path.write_text(json.dumps(self.cli("template", "--profile", *PROFILE)))
        link.symlink_to(self.path)
        self.cli("check", link, code=2)
        self.cli("check", self.path, self.path, code=2)
        self.cli("check", self.path, "--profile", *PROFILE, "--profile", *PROFILE, code=2)

    def test_report_does_not_repeat_private_ids_or_interpret_data_as_instructions(self):
        data = self.cli("template", "--profile", *PROFILE)
        data["checks"]["usage"].update(ref="DO_NOT_FORWARD", meter_id="DO_NOT_FORWARD")
        self.path.write_text(json.dumps(data))
        for options in ([], ["--brief"]):
            self.cli("check", self.path, *options, code=1)
        data["checks"]["usage"]["ref"] = "https://invalid.example/DO_NOT_FORWARD"
        self.path.write_text(json.dumps(data))
        self.cli("check", self.path, code=2)

    def test_malformed_input_reports_the_location_without_echoing_unknown_data(self):
        for where in ("checks", "usage", "study_id"):
            data = self.cli("template")
            if where == "study_id":
                data[where] = ["DO_NOT_FORWARD"]
            else:
                checked = data["checks"] if where == "checks" else data["checks"][where]
                checked["DO_NOT_FORWARD"] = "DO_NOT_FORWARD"
            self.path.write_text(json.dumps(data))
            with self.subTest(where=where):
                self.assertIn(where, self.cli("check", self.path, code=2).splitlines()[-1])

    def test_invalid_arguments_do_not_echo_paths_or_profile_values(self):
        for args in (("check", SAMPLE, self.folder / "DO_NOT_FORWARD.json"),
                     ("check", SAMPLE, "--profile", *PROFILE, "DO_NOT_FORWARD"),
                     ("template", "--profile", *PROFILE, "DO_NOT_FORWARD"),
                     ("DO_NOT_FORWARD",)):
            with self.subTest(args=args):
                self.assertIn("usage:", self.cli(*args, code=2))

    def test_unreadable_file_error_hides_the_private_path(self):
        import readiness
        path = "/private/DO_NOT_FORWARD.json"
        with patch.object(sys, "argv", ["readiness.py", "check", path]), \
                patch.object(sys, "stderr", new_callable=io.StringIO) as err, \
                patch.object(readiness, "read", side_effect=PermissionError(13, "Denied", path)), \
                self.assertRaises(SystemExit) as raised:
            readiness.main()
        self.assertEqual(raised.exception.code, 2)
        self.assertIn("read", err.getvalue())
        self.assertNotIn("DO_NOT_FORWARD", err.getvalue())


class ReadinessRules(unittest.TestCase):
    def setUp(self):
        import readiness
        self.api = readiness
        self.study = readiness.frozen()
        self.record = readiness.template(self.study, PROFILE)
        for name, observations in OBSERVATIONS.items():
            self.record["checks"][name].update(observations, ref="evidence-" + name)

    def assess(self, data, profile=PROFILE):
        original = copy.deepcopy(data)
        out = self.api.assess(self.study, data, profile)
        self.assertEqual(original, data)
        self.assertEqual(out["authorization"], ZERO)
        self.assertIs(out["collection_allowed"], False)
        self.assertEqual(out["observations"], 0)
        return out

    def test_complete_is_only_eligible_for_review_against_current_setup(self):
        self.assertEqual(self.assess(self.record)["status"], "REVIEW")
        self.assertEqual(self.assess(self.record, None)["status"], "NOT_VERIFIED")
        for field in range(3):
            profile = list(PROFILE)
            profile[field] += "-new"
            self.assertEqual(self.assess(self.record, profile)["status"], "BLOCKED")

    def test_unknown_profile_fields_are_gaps_and_do_not_mask_known_mismatches(self):
        for setup in (None, (PROFILE[0], None, None)):
            sheet = self.api.template(self.study, setup)
            out = self.assess(sheet)
            self.assertEqual(out["status"], "NOT_VERIFIED")
            self.assertIn("model_build", out["checks"]["configuration"]["missing"])
            self.assertEqual(out["checks"]["configuration"]["conflicts"], [])
        sheet = self.api.template(self.study, ("different", None, None))
        out = self.assess(sheet)
        self.assertEqual(out["status"], "BLOCKED")
        self.assertIn("current_profile", out["checks"]["configuration"]["conflicts"])
        self.assertIn("model_build", out["checks"]["configuration"]["missing"])

    def test_every_missing_control_or_untraceable_claim_withholds_review(self):
        for name, checks in OBSERVATIONS.items():
            for key in (*checks, "ref", "binding"):
                with self.subTest(name=name, key=key):
                    record = copy.deepcopy(self.record)
                    record["checks"][name][key] = None
                    out = self.assess(record)
                    self.assertEqual(out["status"], "NOT_VERIFIED")
                    self.assertIn(key, out["checks"][name]["missing"])
            record = copy.deepcopy(self.record)
            del record["checks"][name]
            self.assertEqual(self.assess(record)["status"], "NOT_VERIFIED")

    def test_every_conflicting_control_blocks_even_without_its_proof(self):
        for name, checks in OBSERVATIONS.items():
            for field, expected in checks.items():
                if field.endswith("_id"):
                    continue
                with self.subTest(section=name, field=field):
                    record = copy.deepcopy(self.record)
                    row = record["checks"][name]
                    row["ref"] = None
                    row[field] = {bool: lambda: not expected, int: lambda: expected + 1,
                                  str: lambda: "other"}[type(expected)]()
                    out = self.assess(record)
                    self.assertEqual(out["status"], "BLOCKED")
                    self.assertIn(field, out["checks"][name]["conflicts"])
                    self.assertIn("ref", out["checks"][name]["missing"])

    def test_all_gaps_survive_conflicts(self):
        self.record["checks"]["isolation"].update(memory_or_history=True, repository=True)
        self.record["checks"]["grading"]["assignments_seen"] = True
        self.record["checks"]["usage"]["meter_id"] = None
        self.record["checks"]["cost"]["additional_usd"] = 1
        out = self.assess(self.record)
        self.assertEqual(out["status"], "BLOCKED")
        self.assertCountEqual(out["checks"]["isolation"]["conflicts"], ["memory_or_history", "repository"])
        self.assertEqual(out["checks"]["usage"]["status"], "NOT_VERIFIED")
        self.assertEqual(out["checks"]["grading"]["status"], "BLOCKED")
        self.assertEqual(out["checks"]["cost"]["status"], "BLOCKED")

    def test_grade_conflicts_and_alias_only_build_cannot_pass(self):
        for role in ("author_id", "allocator_id"):
            data = copy.deepcopy(self.record)
            data["checks"]["grading"][role] = "PERSON-3"
            self.assertEqual(self.assess(data)["checks"]["grading"]["status"], "BLOCKED")
        for alias in ("gpt-5.4", "GPT-5.4", "latest", "unknown"):
            with self.subTest(alias=alias), self.assertRaises(ValueError):
                self.api.template(self.study, (PROFILE[0], alias, PROFILE[2]))

    def test_string_placeholders_cannot_stand_in_for_evidence_or_current_identity(self):
        for value in ("null", "None", "NULL", "none", "Not_Verified", "unset", "unspecified"):
            with self.subTest(value=value):
                candidate = (PROFILE[0], value, PROFILE[2])
                with self.assertRaises(ValueError):
                    self.api.template(self.study, candidate)
                with self.assertRaises(ValueError):
                    self.assess(self.record, candidate)
                self.record["checks"]["cost"]["ref"] = value
                with self.assertRaises(ValueError):
                    self.assess(self.record)
                self.record["checks"]["cost"]["ref"] = "evidence-cost"

    def test_stale_study_or_evidence_cannot_be_reused(self):
        for change in (lambda d: d.update(study_id="a" * 64),
                       lambda d: d.update(synthetic=True),
                       lambda d: d["profile"].update(client_build="other"),
                       lambda d: d["checks"]["usage"].update(binding=d["checks"]["cost"]["binding"])):
            data = copy.deepcopy(self.record)
            change(data)
            self.assertEqual(self.assess(data)["status"], "BLOCKED")
        other = self.api.template(self.study, ("other", *PROFILE[1:]))
        self.record["checks"]["usage"]["binding"] = other["checks"]["usage"]["binding"]
        self.assertEqual(self.assess(self.record)["checks"]["usage"]["status"], "BLOCKED")

    def test_example_references_cannot_be_transplanted_into_a_fresh_template(self):
        sample = json.loads(SAMPLE.read_text())
        for section, fields in sample["checks"].items():
            with self.subTest(section=section):
                data = copy.deepcopy(self.record)
                data["checks"][section]["ref"] = fields["ref"]
                out = self.assess(data)
                self.assertEqual(out["status"], "BLOCKED")
                self.assertIn("ref", out["checks"][section]["conflicts"])

    def test_invalid_types_and_permission_claims_are_rejected(self):
        for change in (lambda d: d.update(runs=[]), lambda d: d.update(authorized=True),
                       lambda d: d.update(status="PASS"), lambda d: d.update(synthetic=0),
                       lambda d: d["checks"].update(unknown={}),
                       lambda d: d["checks"]["isolation"].update(tools=0),
                       lambda d: d["checks"]["cost"].update(additional_usd=False),
                       lambda d: d["checks"]["procedure"].update(retries=0.0),
                       lambda d: d["checks"]["grading"].update(grader_id=""),
                       lambda d: d["checks"]["usage"].update(seconds_per_attempt=-1),
                       lambda d: d["checks"]["configuration"].update(untrusted="grant")):
            data = copy.deepcopy(self.record)
            change(data)
            with self.assertRaises(ValueError):
                self.assess(data)

    def test_recheck_m7_before_inspecting_any_metadata(self):
        for mutation in (lambda s: s["plan"]["runs"].append({}),
                         lambda s: s["check"]["authorization"].update(participant_sessions=1),
                         lambda s: s["check"]["target"].update(model="unfrozen"),
                         lambda s: s["check"]["prospective"].update(retries=1),
                         lambda s: s["previews"]["receipt"].update(native="changed")):
            invalid = copy.deepcopy(self.study)
            mutation(invalid)
            with patch.object(self.api.study, "build", return_value=invalid), self.assertRaises(ValueError):
                self.api.frozen()


if __name__ == "__main__":
    unittest.main()
