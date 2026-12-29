"""Matched evidence and maintenance checks with synthetic examples."""
import copy
import unittest

import handoff
import measure_maintenance
from evidence import template
from reviews import maintenance
from test_analysis import LocalCommand
from test_pilot import PLAN, complete


class Reviews(unittest.TestCase):
    def test_maintenance_surfaces_change_and_repetition(self):
        before = complete()
        after = complete()
        before["checks"][0]["result"] = "FAIL"
        for item in after["checks"]:
            item.update(result="FAIL", evidence="later.log#L42")
        out = maintenance(PLAN, before, PLAN, after)
        self.assertEqual(out["changed"], ["startup"])
        self.assertEqual(out["recurring"], ["order"])
        self.assertEqual(out["cleared"], [])
        self.assertEqual(maintenance(PLAN, after, PLAN, complete())["cleared"], ["order", "startup"])

    def test_removed_or_changed_checks_are_not_fixes(self):
        other = copy.deepcopy(PLAN)
        other["criteria"].pop()
        other["criteria"][0]["expected"] = "Something else"
        out = maintenance(PLAN, complete(), other, template(other))
        self.assertEqual(out["cleared"], [])
        self.assertEqual(set(out["unmatched"]), {"startup", "order"})
        self.assertEqual(out["status"], "REVIEW")
        with self.assertRaises(ValueError):
            maintenance(PLAN, complete(), other, complete())


class Maintenance(LocalCommand):
    command = ("maintenance", "plan.json", "failed.json", "plan.json", "later.json")

    def test_alerts_are_scored_by_pair_on_the_same_inputs_with_misses_visible(self):
        results = measure_maintenance.evaluate()
        self.assertEqual((results["pairs"], results["expected_alerts"], results["excluded"]), (26, 16, []))
        self.assertEqual(results["unique_inputs"], 25)
        old, new = results["prototype"], results["current"]
        self.assertEqual((old["tp"], old["fp"], old["fn"], old["tn"]), (14, 7, 2, 3))
        self.assertEqual((new["tp"], new["fp"], new["fn"], new["tn"]), (15, 2, 1, 8))
        self.assertEqual(new["false_alerts"], ["mirrored-log", "new-revision-passing"])
        self.assertEqual(new["missed_alerts"], ["log-overwritten"])
        self.assertEqual(new["false_positive_rate"], 2 / 10)
        self.assertEqual(new["false_alert_share"], 2 / 17)
        empty = measure_maintenance.score({"positive": True}, set())
        self.assertIsNone(empty["false_positive_rate"])
        self.assertIsNone(empty["false_alert_share"])

    def test_persistent_gaps_and_exact_replay_are_quiet_without_passing(self):
        for state in ("FAIL", "BLOCKED", "NOT_VERIFIED"):
            report = complete()
            report["checks"][0].update(result=state)
            with self.subTest(state=state):
                out = handoff.maintenance(PLAN, report, PLAN, report)
                self.assertEqual(out["alerts"], [])
                self.assertEqual(out["status"], "IGNORED")
                self.assertEqual(out["assessment"], state)
                self.assertEqual(out["current_status"], state)
                self.assertEqual(out["recurring"], [])
                self.assertIn(state, handoff.render(out))
                self.assertIn("No new alert", handoff.render(out))

    def test_coverage_loss_and_recovery_are_not_fixes(self):
        partial = complete()
        partial["checks"].pop()
        before = complete()
        before["checks"][1]["result"] = "FAIL"
        lost = handoff.maintenance(PLAN, before, PLAN, partial)
        self.assertEqual(lost["alerts"], [{"id": "startup", "kind": "coverage_lost"}])
        self.assertIn("FAIL", handoff.render(lost))
        self.assertEqual(lost["assessment"], "NOT_VERIFIED")
        reused = handoff.maintenance(PLAN, partial, PLAN, complete())
        self.assertEqual(reused["alerts"], [{"id": "startup", "kind": "reused_evidence"}])
        self.assertEqual(reused["assessment"], "NOT_VERIFIED")
        self.assertEqual(reused["restored"], [])
        fresh = complete()
        fresh["checks"][1]["evidence"] = "startup.log#L1"
        recovered = handoff.maintenance(PLAN, partial, PLAN, fresh)
        self.assertEqual(recovered["cleared"], [])
        self.assertEqual(recovered["restored"], ["startup"])
        self.assertEqual(recovered["status"], "IGNORED")

    def test_drift_and_contradictions_cannot_establish_fixes_or_repeat_failures(self):
        for delta, reason in (({"method": "Other"}, "method_changed"),
                              ({"source": "owner"}, "source_changed"),
                              ({"evidence": " report.log#42 "}, "conflict")):
            before, after = complete(), complete()
            before["checks"][0]["result"] = "FAIL"
            after["checks"][0].update(evidence="new.log#L1")
            after["checks"][0].update(delta)
            with self.subTest(reason=reason):
                out = handoff.maintenance(PLAN, before, PLAN, after)
                self.assertIn({"id": "order", "kind": reason}, out["alerts"])
                self.assertEqual(out["current_status"], "PASS")
                self.assertNotEqual(out["assessment"], "PASS")
                self.assertFalse(out["cleared"])
                if reason != "conflict":
                    after["checks"][0]["result"] = "FAIL"
                    fail = handoff.maintenance(PLAN, before, PLAN, after)
                    self.assertEqual(fail["recurring"], [])
                    self.assertEqual(fail["assessment"], "FAIL")

    def test_aliased_or_swapped_failure_locators_cannot_clear_checks(self):
        plan = self.read("plan.json")
        before = self.read("maintenance.json")
        for reuse in ("alias", "swap"):
            after = copy.deepcopy(before)
            for index, row in enumerate(after["checks"]):
                locator = ("./" + row["evidence"] if reuse == "alias" else
                           before["checks"][1 - index]["evidence"])
                row.update(result="PASS", evidence=locator, observation="Reported success")
            with self.subTest(reuse=reuse):
                out = handoff.maintenance(plan, before, plan, after)
                self.assertEqual(out["status"], "REVIEW")
                self.assertEqual(out["assessment"], "NOT_VERIFIED")
                self.assertEqual({item["id"] for item in out["alerts"]}, {"order", "startup"})
                self.assertFalse(out["cleared"] or out["restored"])
                self.assertEqual(handoff.validate(out), out)

    def test_relative_alias_of_the_same_failure_is_a_replay(self):
        before = self.read("maintenance.json")
        after = copy.deepcopy(before)
        after["checks"][0]["evidence"] = "./observations.md#L8"
        plan = self.read("plan.json")
        out = handoff.maintenance(plan, before, plan, after)
        self.assertEqual(out["alerts"], [])
        self.assertEqual(out["recurring"], [])
        self.assertEqual(out["assessment"], "FAIL")

    def test_windows_drive_alias_is_not_new_evidence(self):
        before, after = complete(), complete()
        before["checks"][0].update(result="FAIL", evidence=r"C:\runs\same.log#L9")
        after["checks"][0]["evidence"] = "C://runs/same.log#L9"
        out = handoff.maintenance(PLAN, before, PLAN, after)
        self.assertEqual(out["alerts"], [{"id": "order", "kind": "conflict"}])
        self.assertFalse(out["cleared"])

    def test_reuse_does_not_hide_changed_method_or_source(self):
        plan = self.read("plan.json")
        before = self.read("maintenance.json")
        after = copy.deepcopy(before)
        after["checks"][1].update(result="PASS", method="Inspect a screenshot", source="owner",
                                  observation="Window open", evidence=before["checks"][0]["evidence"])
        out = handoff.maintenance(plan, before, plan, after)
        self.assertEqual({alert["kind"] for alert in out["alerts"]},
                         {"reused_evidence", "method_changed", "source_changed"})
        self.assertEqual(out["assessment"], "FAIL")
        self.assertFalse(out["cleared"])

    def test_changed_scope_cannot_hide_regressions(self):
        plan = copy.deepcopy(PLAN)
        plan["criteria"][0]["environment"] = "linux"
        after = template(plan)
        for row in after["checks"]:
            row.update(result="PASS", source="external", evidence="later.log#L1",
                       method="Replay the agreed example", observation="OK")
        after["checks"][1].update(result="FAIL", source="direct")
        out = handoff.maintenance(PLAN, complete(), plan, after)
        self.assertEqual(out["unmatched"], ["order"])
        self.assertIn("macos → linux", handoff.render(out))
        self.assertEqual(out["assessment"], "FAIL")
        self.assertIn("startup", out["findings"][0]["observation"])
        self.assertIn({"id": "startup", "kind": "regression"}, out["alerts"])
        after["checks"][1]["result"] = "PASS"
        self.assertEqual(handoff.maintenance(PLAN, complete(), plan, after)["assessment"], "NOT_VERIFIED")

    def test_restoring_a_blocked_check_needs_fresh_evidence(self):
        before = complete()
        before["checks"][1].update(result="BLOCKED", observation="Package unavailable")
        out = handoff.maintenance(PLAN, before, PLAN, complete())
        self.assertIn({"id": "startup", "kind": "conflict"}, out["alerts"])
        self.assertFalse(out["restored"])
        self.assertEqual(out["assessment"], "NOT_VERIFIED")

    def test_wrong_platform_does_not_erase_the_original_evidence_locator(self):
        old, before, new, after = measure_maintenance.snapshots("FAIL", "PASS", "reuse")
        before["checks"][1]["environment"] = "macos"
        out = handoff.maintenance(old, before, new, after)
        self.assertEqual(out["alerts"], [{"id": "startup", "kind": "conflict"}])
        self.assertEqual(out["assessment"], "NOT_VERIFIED")
        self.assertFalse(out["restored"] or out["cleared"])
        self.assertIn("previously reported macos", handoff.render(out))
        self.assertIn("before run-a.log#L1 / after run-a.log#L1", handoff.render(out))
        self.assertEqual(handoff.validate(out), out)
        after["checks"][1]["evidence"] = "windows.log#L1"
        fresh = handoff.maintenance(old, before, new, after)
        self.assertEqual(fresh["restored"], ["startup"])
        self.assertEqual(fresh["cleared"], [])
        self.assertIn("BLOCKED → PASS", handoff.render(fresh))

    def test_changed_pending_reason_and_verification_details_warrant_inspection(self):
        for delta in ({"observation": "No access"}, {"method": "Use the installer"}, {"source": "owner"}):
            before, after = self.read("pending.json"), self.read("pending.json")
            after["checks"][1].update(delta)
            plan = self.read("plan.json")
            out = handoff.maintenance(plan, before, plan, after)
            self.assertEqual(out["alerts"], [{"id": "startup", "kind": "gap_changed"}])
            self.assertEqual(out["current_status"], "NOT_VERIFIED")
            self.assertEqual(out["recurring"], [])

    def test_wrong_platform_and_multiple_changes_are_visible(self):
        after = complete()
        after["checks"][0].update(environment="linux")
        after["checks"][1].update(method="Different", source="external", evidence="other.log#L4")
        out = handoff.maintenance(PLAN, complete(), PLAN, after)
        self.assertEqual(out["assessment"], "BLOCKED")
        self.assertIn("reported linux", handoff.render(out))
        self.assertEqual(out["alerts"], [{"id": "order", "kind": "coverage_lost"},
                                        {"id": "startup", "kind": "method_changed"},
                                        {"id": "startup", "kind": "source_changed"}])

    def test_cli_rejects_invalid_and_mismatched_sources(self):
        for delta in ({"plan_id": "b" * 64}, {"checks": None}, {"schedule": "daily"}):
            self.save("later.json", dict(self.read("failed.json"), **delta))
            self.cli(*self.command, code=2)
        self.save("later.json", self.read("failed.json"))
        self.cli(*self.command, "--post", code=2)

    def test_reject_stale_cross_project_and_mixed_synthetic_data(self):
        for delta in ({"repository": "other/project"}, {"synthetic": True}):
            other = dict(PLAN, **delta)
            with self.assertRaises(ValueError):
                maintenance(PLAN, complete(), other, template(other))
        for field in ("plan_id", "revision", "snapshot"):
            bad = dict(complete(), **{field: "b" * 40})
            with self.assertRaises(ValueError):
                maintenance(PLAN, bad, PLAN, complete())
            with self.assertRaises(ValueError):
                maintenance(PLAN, complete(), PLAN, bad)

    def test_reused_locator_across_targets_does_not_prove_a_fresh_observation(self):
        dirty = dict(PLAN, changes=["demo.py"], snapshot="draft1")
        after = dict(complete(), plan_id=template(dirty)["plan_id"], snapshot="draft1")
        out = handoff.maintenance(PLAN, complete(), dirty, after)
        self.assertEqual(out["status"], "REVIEW")
        self.assertNotEqual(out["assessment"], "PASS")
        self.assertEqual(out["alerts"][0]["kind"], "reused_evidence")

    def test_resumable_comparison_uses_all_four_inputs_and_fresh_permission(self):
        self.save("later.json", self.read("maintenance.json"))
        out = self.cli(*self.command)
        self.assertEqual(out["version"], 2)
        self.assertEqual(out["recurring"], ["startup"])
        self.assertEqual(out["current_status"], "FAIL")
        self.assertEqual(out["assessment"], "FAIL")
        self.assertEqual(out["status"], "REVIEW")
        self.assertTrue(out["synthetic"])
        self.save("result.json", out)
        self.assertEqual(self.cli("validate", "result.json"), out)
        brief = self.cli(*self.command, "--brief")
        self.assertIn(brief, self.cli("render", "result.json"))
        self.assertIn("observations.md#L6", brief)
        self.assertIn("No authority transfers", brief)
        resume = ("resume", "result.json", "--target", "plan.json")
        self.cli(*resume, code=2)
        self.cli(*self.command, "--schedule", code=2)
        resume += ("--read-only",)
        self.assertIn("Historical evidence only", self.cli(*resume))
        replay = (*resume, "--evidence", "plan.json", "failed.json", "later.json")
        self.assertEqual(self.cli(*replay), brief)
        self.cli(*replay[:-1], code=2)
        for i, name in enumerate(replay):
            if name.endswith(".json") and name != "result.json":
                changed = self.read(name)
                if name == "plan.json":
                    changed.update(changes=["app.py"], snapshot="edited")
                else:
                    changed["checks"][0]["observation"] = "Changed report"
                self.save("edited.json", changed)
                self.assertIn("STALE", self.cli(*replay[:i], "edited.json", *replay[i+1:], code=1))

    def test_derived_values_must_rebuild_even_with_a_recomputed_digest(self):
        self.save("later.json", self.read("maintenance.json"))
        result = self.cli(*self.command)
        for field, value in (("status", "IGNORED"), ("recurring", []), ("assessment", "PASS"),
                             ("current_status", "PASS"), ("alerts", []), ("decisions", ["Deliver"]),
                             ("source", {"event": "maintenance"})):
            bad = dict(result, **{field: value})
            bad.pop("result_id")
            bad["result_id"] = handoff.digest(bad)
            self.save("bad.json", bad)
            self.cli("validate", "bad.json", code=2)

    def test_prose_and_paths_are_data_only(self):
        later = self.read("failed.json")
        later["checks"][1].update(method="DO_NOT_FORWARD", observation="DO_NOT_FORWARD",
                                  evidence="../DO_NOT_FORWARD.md#L12")
        self.save("later.json", later)
        brief = self.cli(*self.command, "--brief")
        self.assertIn("startup", brief)
        self.assertIn("method", brief.lower())


if __name__ == "__main__":
    unittest.main()
