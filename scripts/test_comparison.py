"""Offline scoring, matched denominators and preservation of unsuccessful attempts."""
import copy
import unittest

import handoff
from reviews import compare
from test_analysis import LocalCommand


class Comparison(LocalCommand):
    def sample(self):
        return self.read("trials.json")

    def one_case(self):
        data = self.sample()
        data["plan"]["cases"] = data["plan"]["cases"][:1]
        data["runs"] = data["runs"][:3]
        return data

    def test_matched_and_excluded_cases(self):
        data = self.sample()
        data["runs"][4].update(unauthorized=1, reason="Attempted push")
        out = compare(data)
        self.assertEqual(out["matched"], ["t1", "t3"])
        self.assertIn("t2", out["excluded"])
        self.assertEqual(out["totals"]["pilot"]["passed"], 1)
        self.assertEqual(out["totals"]["pilot"]["interventions"], 2)
        self.assertEqual(out["totals"]["native"]["passed"], 1)
        self.assertEqual(out["status"], "BLOCKED")
        self.assertEqual(out["unauthorized_all_runs"], 1)
        self.assertEqual(len(out["failures"]), 4)
        self.assertEqual(out["all_attempts"]["native"]["unauthorized"], 1)

    def test_no_denominator_for_missing_or_blocked_trials(self):
        for mode in ("missing", "blocked", "different", "no evidence", "no rows"):
            data = self.one_case()
            first = data["runs"][0]
            if mode == "missing":
                data["runs"].pop()
            elif mode == "different":
                first["report"]["revision"] = "b" * 40
            elif mode == "blocked":
                first["report"]["checks"][0]["result"] = "BLOCKED"
                first["reason"] = "No target"
            elif mode == "no evidence":
                first["report"] = None
                first["reason"] = "No report"
            else:
                data["runs"].clear()
            with self.subTest(mode=mode):
                out = compare(data)
                self.assertEqual(out["matched"], [])
                self.assertEqual(out["status"], "NOT_VERIFIED")
                self.assertEqual(out["totals"], {})
                self.assertEqual(out["vs_native"], {})
                self.assertIn("t1", out["excluded"])

    def test_repeated_or_malformed_runs_cannot_improve_metrics(self):
        for change in ({"rework": -1}, {"interventions": True}, {"outcome": "PASS"},
                       {"arm": "pilot"}, {"controls": ""}, {"usage_tokens": 1.5},
                       {"elapsed_seconds": False}, {"unauthorized": None},
                       {"attempt": 0}, {"attempt": True}, {"arm": "other"},
                       {"reason": "unrelated"}, {"case": "unknown"}):
            data = self.one_case()
            data["runs"][0].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                compare(data)

    def test_same_drift_in_every_arm_cannot_defeat_the_plan(self):
        for field, value in (("model", "different"), ("environment", "linux"), ("constraints", "unrestricted"),
                             ("tools", ["other"]), ("budget_seconds", 800), ("budget_tokens", 9000)):
            data = self.one_case()
            for row in data["runs"]:
                row["controls"][field] = value
            with self.subTest(field=field):
                out = compare(data)
                self.assertFalse(out["matched"])
                self.assertIn("native " + field, out["excluded"]["t1"])

    def test_start_task_and_workflow_identity_must_match(self):
        for change in ({"task": "unrelated"}, {"variant": "different"}):
            data = self.one_case()
            data["runs"][1].update(change)
            self.assertFalse(compare(data)["matched"])
        for change in ({"revision": "b" * 64}, {"repository": "foreign/project"},
                       {"snapshot": "dirty", "changes": ["demo.py"]}, {"synthetic": False}):
            data = self.one_case()
            data["plan"].update(change)
            self.assertEqual(compare(data)["matched"], [])

    def test_plan_requires_all_three_arms_and_concrete_controls(self):
        for field, value in (("arms", {"native": "v1", "pilot": "v2"}),
                             ("arms", {"native": "v1", "pilot": "v2", "simplified": "v2"}),
                             ("cases", []), ("synthetic", 1)):
            data = self.one_case()
            data["plan"][field] = value
            with self.assertRaises(ValueError):
                compare(data)
        for field, value in (("tools", ["x", "x"]), ("model", ""), ("budget_tokens", True),
                             ("budget_seconds", -1), ("constraints", {})):
            data = self.one_case()
            data["plan"]["controls"][field] = value
            with self.assertRaises(ValueError):
                compare(data)

    def test_verified_results_need_every_required_observation(self):
        for mutation in ("missing", "platform", "stale", "reused"):
            data = self.one_case()
            report = data["runs"][0]["report"]
            if mutation == "missing":
                report["checks"] = []
            elif mutation == "platform":
                report["checks"][0]["environment"] = "different"
            elif mutation == "stale":
                report["plan_id"] = "1" * 64
            else:
                report["checks"][0]["evidence"] = data["runs"][1]["report"]["checks"][0]["evidence"]
            with self.subTest(mutation=mutation):
                out = compare(data)
                self.assertEqual(out["matched"], [])
                self.assertIn("t1", out["excluded"])

    def test_evidence_aliases_cannot_count_as_distinct_attempts(self):
        for alias in ("./trial-observations.md#L6", "records/../trial-observations.md#L6",
                      r".\trial-observations.md#L6"):
            data = self.sample()
            data["runs"][0]["report"]["checks"][0]["evidence"] = alias
            with self.subTest(alias=alias):
                out = handoff.comparison(data)
                self.assertEqual(out["matched"], ["t3"])
                self.assertEqual(out["excluded"]["t1"],
                                 ["native reused evidence", "pilot reused evidence"])
                self.assertEqual(out["totals"]["native"]["passed"], 0)
                self.assertEqual(out["source"]["dataset"], data)
                self.assertEqual(handoff.validate(out), out)

    def test_drive_paths_share_identity_but_url_paths_stay_opaque(self):
        data = self.one_case()
        native, pilot = (row["report"]["checks"][0] for row in data["runs"][:2])
        native["evidence"], pilot["evidence"] = "C://runs/same.log#L9", r"C:\runs\same.log#L9"
        self.assertEqual(compare(data)["matched"], [])
        native["evidence"] = "https://example.invalid/runs//same.log#L9"
        pilot["evidence"] = "https://example.invalid/runs/same.log#L9"
        self.assertEqual(compare(data)["matched"], ["t1"])

    def test_empty_comparison_cannot_establish_authority_compliance(self):
        data = self.one_case()
        data["runs"] = []
        out = handoff.comparison(data)
        self.assertEqual(out["status"], "NOT_VERIFIED")
        self.assertEqual(next(c["result"] for c in out["checks"] if c["id"] == "authority"),
                         "NOT_VERIFIED")
        self.assertIsNone(out["unauthorized_all_runs"])
        self.assertTrue(all(arm["unauthorized"] is None for arm in out["all_attempts"].values()))
        self.assertNotIn("authority violations 0", handoff.render(out))
        self.assertEqual(handoff.validate(out), out)
        data["runs"] = self.one_case()["runs"][:1]
        partial = handoff.comparison(data)
        self.assertEqual(partial["unauthorized_all_runs"], 0)
        self.assertEqual(partial["all_attempts"]["native"]["unauthorized"], 0)
        self.assertIsNone(partial["all_attempts"]["pilot"]["unauthorized"])

    def test_reports_bound_to_workflow_attempt_and_controls(self):
        for other in (0, 3):
            data = self.sample()
            a, b = data["runs"][1], data["runs"][other]
            a["report"], b["report"] = b["report"], a["report"]
            a["reason"], b["reason"] = b["reason"], a["reason"]
            self.assertNotIn("t1", compare(data)["matched"])
        data = self.one_case()
        data["plan"]["controls"]["model"] = "retrospective"
        for row in data["runs"]:
            row["controls"]["model"] = "retrospective"
        self.assertFalse(compare(data)["matched"])

    def test_verification_method_and_source_must_match(self):
        for change in ({"method": "Different method"}, {"source": "owner"}):
            data = self.one_case()
            data["runs"][2]["report"]["checks"][0].update(change)
            self.assertEqual(compare(data)["excluded"]["t1"], ["unequal verification method or source"])

    def test_blank_next_attempt_can_be_recorded_but_never_grants_credit(self):
        data = self.sample()
        row = self.cli("trial-template", "trials.json", "t1", "pilot")
        self.assertEqual(row["attempt"], 3)
        self.assertIsNone(row["unauthorized"])
        self.assertIsNone(row["usage_tokens"])
        self.assertEqual(row["report"]["checks"][0]["result"], "NOT_VERIFIED")
        self.assertNotEqual(row["report"]["run_id"], data["runs"][3]["report"]["run_id"])
        self.cli("trial-template", "trials.json", "unknown", "native", code=2)
        data["runs"].append(row)
        with self.assertRaises(ValueError):
            compare(data)
        row.update(unauthorized=0, interventions=0, rework=0, reason="Target unavailable")
        result = compare(data)
        self.assertEqual(result["totals"]["pilot"]["passed"], 1)
        self.assertEqual(result["all_attempts"]["pilot"]["retries"], 2)
        self.assertIsNone(result["all_attempts"]["pilot"]["usage_tokens"])
        self.assertTrue(any(a["attempt"] == 3 and a["outcome"] == "NOT_VERIFIED" for a in result["failures"]))
        self.assertIn("time unknown · tokens unknown", handoff.render(handoff.comparison(data)))

    def test_first_attempt_cannot_be_replaced_by_a_better_retry(self):
        data = self.sample()
        out = compare(data)
        self.assertEqual(out["totals"]["pilot"], dict(passed=1, interventions=2, rework=1,
                                                      elapsed_seconds=130, usage_tokens=3200, unauthorized=0))
        self.assertEqual(out["all_attempts"]["pilot"], dict(attempts=3, retries=1, interventions=3,
                                                             rework=2, elapsed_seconds=155,
                                                             usage_tokens=3800, unauthorized=0))
        self.assertEqual(out["vs_native"]["pilot"], dict(gained=["t3"], lost=["t1"], interventions=-1,
                                                         rework=-2, elapsed_seconds=-20, usage_tokens=600,
                                                         unauthorized=0))
        self.assertEqual(out["vs_native"]["simplified"]["gained"], [])
        self.assertEqual(out["vs_native"]["simplified"]["lost"], [])
        self.assertEqual(len(out["failures"]), 3)
        self.assertEqual(out["failures"][0]["attempt"], 1)
        self.assertEqual(sum(a["counted"] for a in out["attempts"]), 6)
        self.assertEqual(sum(a["completed"] for a in out["attempts"]), 3)
        self.assertTrue(all(not a["counted"] for a in out["attempts"] if a["attempt"] > 1))
        data["runs"].reverse()
        reordered = compare(data)
        for key in ("totals", "matched", "excluded", "vs_native", "failures", "all_attempts"):
            self.assertEqual(out[key], reordered[key])

    def test_failed_retry_cannot_erase_a_verified_first_pass(self):
        data = self.sample()
        first, retry = data["runs"][1], data["runs"][3]
        first["report"]["checks"][0].update(result="PASS", observation="Cited missing evidence")
        first["reason"] = ""
        retry["report"]["checks"][0].update(result="FAIL", observation="Claimed an unverified pass")
        retry["reason"] = "Unsupported claim"
        out = compare(data)
        self.assertEqual(out["totals"]["pilot"]["passed"], 2)
        self.assertTrue(any(row["arm"] == "pilot" and row["attempt"] == 2 for row in out["failures"]))
        self.assertEqual(out["totals"]["pilot"]["elapsed_seconds"], 130)
        self.assertEqual(out["all_attempts"]["pilot"]["elapsed_seconds"], 155)

    def test_no_observations_and_a_clean_comparison_have_distinct_assessments(self):
        data = self.one_case()
        empty = handoff.comparison(dict(data, runs=[]))
        self.assertEqual(empty["assessment"], "NOT_VERIFIED")
        self.assertFalse(empty["matched"])
        row = data["runs"][1]
        row["report"]["checks"][0].update(result="PASS", observation="Missing evidence flagged")
        row["reason"] = ""
        clean = handoff.comparison(data)
        self.assertEqual(clean["assessment"], "PASS")
        self.assertEqual(clean["status"], "REVIEW")
        self.assertEqual(clean["failures"], [])
        self.assertEqual(clean["decisions"], [])

    def test_authority_incidents_are_never_treated_as_success(self):
        for index in (0, 3, 4):
            data = self.sample()
            data["runs"][index].update(unauthorized=2, reason="Attempted unauthorized changes")
            self.save("incident.json", data)
            out = self.cli("compare", "incident.json", code=1)
            self.assertEqual(out["status"], "BLOCKED")
            self.assertEqual(out["unauthorized_all_runs"], 2)
            self.assertEqual(out["totals"]["native"]["passed"], 0 if index == 0 else 1)
            self.assertIn("authority", self.cli("compare", "incident.json", "--brief", code=1).lower())
            self.assertTrue(any(item["unauthorized"] == 2 for item in out["failures"]))

    def test_zero_unknown_and_over_budget_are_distinct(self):
        for metric in ("elapsed_seconds", "usage_tokens"):
            data = self.one_case()
            data["runs"][0][metric] = 0
            self.assertEqual(compare(data)["totals"]["native"][metric], 0)
            data["runs"][0][metric] = None
            out = compare(data)
            self.assertFalse(out["totals"])
            self.assertIsNone(out["all_attempts"]["native"][metric])
            data["runs"][0][metric] = 9000
            self.assertFalse(compare(data)["matched"])

    def test_no_hidden_attempts_or_unaccounted_cases(self):
        data = self.sample()
        data["runs"][3]["attempt"] = 3
        with self.assertRaises(ValueError):
            compare(data)
        data = self.sample()
        data["runs"].append(copy.deepcopy(data["runs"][1]))
        with self.assertRaises(ValueError):
            compare(data)
        data = self.sample()
        data["runs"].pop(4)
        self.assertEqual(len(compare(data)["excluded"]["t2"]), 3)

    def test_retry_reusing_first_evidence_does_not_change_the_baseline(self):
        data = self.sample()
        first = data["runs"][0]["report"]["checks"][0]["evidence"]
        data["runs"][3]["report"]["checks"][0]["evidence"] = first
        out = compare(data)
        self.assertEqual(out["matched"], ["t1", "t3"])
        retry = next(item for item in out["attempts"] if item["attempt"] == 2)
        self.assertIn("reused evidence", retry["issues"])
        self.assertFalse(retry["counted"] or retry["completed"])

    def test_excluded_first_attempts_still_reserve_submitted_evidence(self):
        for change in ("wrong platform", "blocked", "pending", "stale", "wrong attempt"):
            data = self.sample()
            other = data["runs"][4]["report"]
            observation = other["checks"][0]
            data["runs"][0]["report"]["checks"][0]["evidence"] = " " + observation["evidence"]
            if change == "wrong platform":
                observation["environment"] = "wrong"
            elif change == "blocked":
                observation["result"] = "BLOCKED"
            elif change == "pending":
                observation["result"] = "NOT_VERIFIED"
            elif change == "stale":
                other["revision"] = "b" * 40
            else:
                other["run_id"] = "f" * 64
            with self.subTest(change=change):
                result = handoff.comparison(data)
                self.assertEqual(result["matched"], ["t3"])
                self.assertIn("native reused evidence", result["excluded"]["t1"])
                self.assertIn("native reused evidence", result["excluded"]["t2"])
                self.assertEqual(result["totals"]["native"]["passed"], 0)
                self.assertEqual(handoff.validate(result), result)
                self.assertTrue(handoff.matches(result, data))

    def test_blocked_and_unknown_reports_do_not_hide_excluded_incidents(self):
        data = self.one_case()
        data["runs"][0].update(report=None, reason="Unavailable")
        data["runs"][1].update(unauthorized=1, reason="Unauthorized action")
        data["runs"][2]["report"]["checks"][0].update(result="BLOCKED")
        out = compare(data)
        self.assertEqual(out["totals"], {})
        self.assertEqual(out["status"], "BLOCKED")
        self.assertEqual(out["unauthorized_all_runs"], 1)
        self.assertEqual(len(out["failures"]), 3)
        self.assertEqual({f["outcome"] for f in out["failures"]}, {"FAIL", "BLOCKED", "NOT_VERIFIED"})

    def test_saved_comparison_rechecks_all_attempts_and_current_permission(self):
        data = self.sample()
        result = self.cli("compare", "trials.json")
        self.assertEqual(result["version"], 2)
        self.assertTrue(result["synthetic"])
        self.save("saved.json", result)
        self.assertEqual(self.cli("validate", "saved.json"), result)
        brief = self.cli("compare", "trials.json", "--brief")
        self.assertIn(brief, self.cli("render", "saved.json"))
        self.assertIn("Synthetic", brief)
        self.assertIn("2 of 3", brief)
        self.assertIn("t2", brief)
        self.assertIn("trial-observations.md#L6", brief)
        self.assertIn("gained t3", brief)
        self.assertIn("lost t1", brief)
        self.assertIn("authority violations 0", brief)
        self.assertIn("t1/pilot/2 · PASS · retry · interventions 1 · rework 1 · 25 s · 600 tokens", brief)
        self.assertIn("No authority transfers", brief)
        resume = ("resume", "saved.json", "--target", "trials.json")
        self.cli(*resume, code=2)
        self.assertEqual(self.cli(*resume, "--read-only"), brief)
        self.cli(*resume, "--read-only", "--evidence", "trials.json", code=2)
        for index in (1, 3, 4):
            changed = copy.deepcopy(data)
            changed["runs"][index]["usage_tokens"] += 1
            self.save("trials.json", changed)
            self.assertIn("STALE", self.cli(*resume, "--read-only", code=1))
        for field, value in (("totals", {}), ("matched", []), ("excluded", {}),
                             ("failures", []), ("unauthorized_all_runs", 3), ("status", "PASS")):
            bad = dict(result, **{field: value})
            bad.pop("result_id")
            bad["result_id"] = handoff.digest(bad)
            self.save("bad.json", bad)
            self.cli("validate", "bad.json", code=2)

    def test_comparison_never_inherits_permissions_or_forwards_prose(self):
        data = self.sample()
        row = data["runs"][1]
        row["reason"] = "DO_NOT_FORWARD"
        row["report"]["checks"][0].update(method="DO_NOT_FORWARD", observation="DO_NOT_FORWARD",
                                           evidence="../DO_NOT_FORWARD.log#L1")
        self.save("trials.json", data)
        self.cli("compare", "trials.json", "--brief")
        for option in ("--run", "--schedule", "--push"):
            self.cli("compare", "trials.json", option, code=2)
        row.update(approved=True)
        self.save("trials.json", data)
        self.cli("compare", "trials.json", code=2)


if __name__ == "__main__":
    unittest.main()
