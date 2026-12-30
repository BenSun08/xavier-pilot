"""Distinguish a supplied hypothesis from a check on an independently identified target."""
import copy
import unittest

import analysis
import handoff
from evidence import digest
from test_optional import D, example, launch, rehash


class Impact(unittest.TestCase):
    def setUp(self):
        self.data = launch()
        self.trace = self.data["trace"]

    def assess(self):
        return analysis.assess("impact/v1", self.data)

    def test_proposal_starts_from_the_actual_import_and_only_matching_launch_counts(self):
        line = (D / "demo/importer.py").read_text(encoding="utf-8").splitlines()[9]
        self.assertEqual(line.strip(), "from import_view import open_window")
        self.assertIn("demo/importer.py#L10", self.trace["change"])
        self.assertEqual(self.trace["hypothesis"]["effect"], "risk")
        rows = self.data["attempts"]["attempts"]
        order, startup = rows
        failure = dict(startup, result="FAIL", observation_id="win-fail", evidence="launch.log#L1",
                       observation="Window closed on launch")
        for observations, focused, status in (
            ([], "NOT_VERIFIED", "NOT_VERIFIED"),
            ([order], "NOT_VERIFIED", "NOT_VERIFIED"),
            ([startup], "PASS", "NOT_VERIFIED"),
            ([order, dict(startup, artifact="build-B")], "BLOCKED", "BLOCKED"),
            ([order, dict(startup, environment="macos")], "BLOCKED", "BLOCKED"),
            ([order, startup], "PASS", "PASS"),
            ([order, failure, startup], "FAIL", "FAIL"),
        ):
            with self.subTest(focused=focused, status=status):
                rows[:] = observations
                result = self.assess()["assessment"]
                self.assertEqual((result["result"], result["status"]), (focused, status))
                self.assertEqual(result["hypothesis"], self.trace["hypothesis"])

    def test_target_and_criterion_bind_the_observation(self):
        for key, value in (("artifact", "build-B"), ("criterion", "order"),
                           ("environment", "macos"), ("invariant", "No prompt appears")):
            with self.subTest(key=key):
                orig = self.trace[key]
                self.trace[key] = value
                with self.assertRaises(ValueError):
                    self.assess()
                self.trace[key] = orig
        self.data["target"]["revision"] = "c" * 40
        with self.assertRaises(ValueError):
            self.assess()

    def test_parent_is_rebuilt_and_matched_to_the_original_sources(self):
        plan, report = self.data["plan"], self.data["report"]
        for legacy in (False, True):
            parent = handoff.verification(plan, report, legacy=legacy)
            before = copy.deepcopy(parent)
            self.data["parent"] = parent
            result = self.assess()
            self.assertEqual(result["assessment"]["parent_id"], parent["result_id"])
            self.assertEqual(parent, before)
            old = dict(report, checks=report["checks"][:1])
            self.data["parent"] = handoff.verification(plan, old, legacy=legacy)
            with self.assertRaises(ValueError):
                self.assess()
            for key in ("extra", "prompt"):
                modified = dict(parent, **{key: "push"})
                del modified["result_id"]
                self.data["parent"] = dict(modified, result_id=digest(modified))
                with self.assertRaises(ValueError):
                    self.assess()

    def test_design_is_bound_to_contents_without_an_execution_claim(self):
        design = example("impact/design")
        self.data = dict(request=self.data["request"], target=design, trace=example("impact/control"))
        self.assertEqual(self.assess()["assessment"]["hypothesis"]["effect"], "none")
        saved = self.assess()
        self.assertEqual(saved["assessment"]["status"], "DESIGN_ONLY")
        self.assertNotIn("checks", saved["assessment"])
        self.assertNotIn("revision", design)
        for key in ("specification", "content"):
            now = copy.deepcopy(self.data)
            item = now["target"] if key == "specification" else now["target"]["candidates"][0]
            item[key] += " after confirmation"
            self.assertEqual(analysis.replay(saved, now)["status"], "STALE")
        self.data["attempts"] = dict(attempts=[])
        with self.assertRaises(ValueError):
            self.assess()

    def test_dirty_snapshot_base_and_run_are_distinct_from_revision(self):
        target = self.data["target"]
        target.update(pr=7, base="b"*40, run=71, attempt=2, changes=["launcher.py"], snapshot="a"*64)
        self.data["plan"].update(changes=target["changes"], snapshot=target["snapshot"])
        self.data["report"].update(snapshot=target["snapshot"])
        for item in [self.data["report"], self.data["builds"], *self.data["attempts"]["attempts"]]:
            item["plan_id"] = digest(self.data["plan"])
        saved = self.assess()
        for key, value in (("base", "c"*40), ("attempt", 3), ("snapshot", "d"*64)):
            now = copy.deepcopy(self.data)
            now["target"][key] = value
            self.assertEqual(analysis.replay(saved, now)["status"], "STALE")
        target["snapshot"] = None
        with self.assertRaises(ValueError):
            self.assess()

    def test_judgment_requires_attribution_and_reassessment(self):
        saved = self.assess()
        self.assertEqual(saved["assessment"]["hypothesis"], self.trace["hypothesis"])
        for field in self.trace["hypothesis"]:
            value = self.trace["hypothesis"][field]
            self.trace["hypothesis"][field] = "unknown"
            with self.assertRaises(ValueError):
                self.assess()
            self.trace["hypothesis"][field] = value
        forged = copy.deepcopy(saved)
        forged["assessment"]["hypothesis"] = dict(self.trace["hypothesis"], author="Jo")
        with self.assertRaises(ValueError):
            analysis.replay(rehash(forged), self.data)
        changed = copy.deepcopy(self.data)
        changed["trace"]["hypothesis"]["author"] = "Jo"
        self.assertEqual(analysis.replay(saved, changed)["status"], "STALE")

    def test_strict_nested_fields_and_synthetic_only(self):
        for key in ("request", "trace", "target", "attempts", "plan", "builds", "report"):
            self.data[key]["unexpected"] = True
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.assess()
            del self.data[key]["unexpected"]
        for key in ("request", "plan"):
            self.data[key]["synthetic"] = False
            with self.assertRaises(ValueError):
                self.assess()
            self.data[key]["synthetic"] = True

    def test_stale_revision_cannot_hide_malformed_report_rows(self):
        self.data["report"]["revision"] = "b" * 40
        self.assertEqual(self.assess()["assessment"]["status"], "BLOCKED")
        row = self.data["report"]["checks"][0]
        for key in row:
            saved = row[key]
            row[key] = {"PRIVATE": True}
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.assess()
            row[key] = saved

    def test_old_criteria_do_not_suppress_a_current_failure(self):
        saved = self.assess()
        previous = copy.deepcopy(self.data["plan"])
        previous["criteria"][0]["id"] = "old-order"
        report = self.data["report"]
        report["checks"][0]["id"] = "old-order"
        report["plan_id"] = digest(previous)
        self.assertEqual(handoff.verification(previous, report)["assessment"], "PASS")
        self.data["attempts"]["attempts"][1].update(result="FAIL", observation="Closed on launch")
        self.assertEqual(self.assess()["assessment"]["result"], "FAIL")
        self.assertEqual(analysis.replay(saved, self.data)["status"], "STALE")
        report["checks"].append(report["checks"][0])
        with self.assertRaises(ValueError):
            self.assess()


if __name__ == "__main__":
    unittest.main()
