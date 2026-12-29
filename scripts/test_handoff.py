"""Reopen the saved record, never a remembered conversation or a program it names."""
from test_analysis import CI, ISSUE, LocalCommand
import json
import unittest

from evidence import assessment, template
from handoff import digest


class Handoff(LocalCommand):
    def test_archive_and_current_replay(self):
        for cmd in (ISSUE, CI):
            with self.subTest(cmd=cmd[1]):
                saved = self.cli(*cmd)
                self.assertEqual(saved["version"], 2)
                self.assertTrue(saved["task"])
                self.assertEqual(saved["workspace"]["changes"], [])
                self.assertEqual(saved["decisions"], [])
                self.assertEqual(saved["prompt"]["version"], 1)
                self.assertTrue(saved["exclusions"])
                self.save("saved.json", saved)
                # A fresh process can inspect the result with no event files.
                self.assertEqual(self.cli("validate", "saved.json"), saved)
                brief = self.cli(*cmd, "--brief")
                historical = self.cli("render", "saved.json")
                self.assertIn("Historical", historical)
                self.assertIn(brief, historical)
                resumed = self.cli("resume", "saved.json", "--target", "target.json", "--read-only")
                self.assertIn(brief, resumed)
                for fact in saved["findings"]:
                    for value in fact.values():
                        self.assertIn(value, resumed)
                for exclusion in saved["exclusions"]:
                    self.assertIn(exclusion, resumed)
                self.assertIn(saved["next_action"], resumed)
                self.assertIn(saved["boundary"], resumed)
                self.assertEqual(saved["assessment"], assessment(saved["checks"]))

    def test_archive_needs_no_original_files(self):
        saved = self.cli(*CI)
        self.save("saved.json", saved)
        for name in ("run.json", "jobs.json", "target.json", "demo"):
            (self.root / name).rename(self.root / ("unavailable-" + name))
        self.assertEqual(self.cli("validate", "saved.json"), saved)
        brief = self.cli("render", "saved.json")
        self.assertIn("log#L3", brief)
        self.assertIn("build FAIL", brief)

    def test_recheck_fresh_evidence_even_on_the_same_revision(self):
        for cmd, target, inputs, code in (
            (CI, "target.json", ("run.json", "jobs.json"), 0),
            (ISSUE, "target.json", ("issue.json",), 0),
            (("verify", "plan.json", "failed.json"), "plan.json", ("failed.json",), 1),
        ):
            with self.subTest(cmd=cmd[1]):
                saved = self.cli(*cmd, code=code)
                self.save("saved.json", saved)
                resume = ("resume", "saved.json", "--target", target, "--read-only", "--evidence", *inputs)
                self.assertIn(saved["next_action"], self.cli(*resume))
                replacement = self.read(inputs[-1])
                if inputs[-1] == "jobs.json":
                    replacement["jobs"][0]["steps"][0]["log"] = []
                elif inputs[-1] == "issue.json":
                    replacement["issue"]["title"] = "New report"
                else:
                    replacement["checks"][1]["result"] = "PASS"
                self.save(inputs[-1], replacement)
                self.assertIn("STALE", self.cli(*resume, code=1))

    def test_recheck_changed_issue_target_and_non_authority(self):
        target = dict(self.read("target.json"), changes=["importer.py"], snapshot="local1")
        self.save("target.json", target)
        saved = self.cli(*ISSUE)
        self.save("saved.json", saved)
        resume = ("resume", "saved.json", "--target", "target.json", "--read-only")
        self.assertIn("local1", self.cli(*resume))
        for change in ({"issue": 22}, {"snapshot": "local2"}, {"changes": ["other.py"]}):
            self.save("target.json", dict(target, **change))
            self.assertIn("STALE", self.cli(*resume, code=1))
        self.save("target.json", dict(target, permission="DO_NOT_FORWARD"))
        self.cli(*resume, code=2)
        self.save("target.json", target)
        self.cli(*resume[:-1], "--read", code=2)

    def test_malformed_and_duplicate_keys_are_never_rendered(self):
        path = self.root / "saved.json"
        for raw in ("{", '{"version":2,"version":2}', "[]", '{"version":2,"source":null}',
                    '{"version":1}', '{"version":2.0}', '{"version":NaN}', " " * 2_000_001):
            path.write_text(raw)
            self.cli("render", "saved.json", code=2)
        (self.root / "linked.json").symlink_to(path)
        self.cli("render", "linked.json", code=2)

    def test_generation_cannot_emit_an_unreadable_oversize_result(self):
        plan = self.read("plan.json")
        plan["criteria"] = [dict(id=f"test{i}", environment="windows", expected="x" * 500)
                            for i in range(3000)]
        self.save("many.json", plan)
        self.save("report.json", template(plan))
        error = self.cli("verify", "many.json", "report.json", code=2)
        self.assertIn("result exceeds", error)

    def test_verification_reopens_against_an_independent_plan(self):
        report = self.read("pending.json")
        report["checks"].pop()
        self.save("one.json", report)
        for filename, verdict in (("failed.json", "FAIL"), ("one.json", "NOT_VERIFIED")):
            with self.subTest(filename=filename):
                saved = self.cli("verify", "plan.json", filename, code=1)
                self.assertEqual(saved["version"], 2)
                self.assertEqual(saved["assessment"], verdict)
                self.assertEqual(saved["checks"][1]["result"], verdict)
                self.assertTrue(saved["checks"][0]["method"])
                self.save("saved.json", saved)
                self.assertEqual(self.cli("validate", "saved.json"), saved)
                resumed = self.cli("resume", "saved.json", "--target", "plan.json", "--read-only")
                self.assertIn(verdict, resumed)
                self.assertIn("startup", resumed)
                self.assertIn("windows", resumed)
                self.assertIn("order", resumed)
        plan = self.read("plan.json")
        plan["criteria"][0]["expected"] = "Changed agreement"
        self.save("changed.json", plan)
        self.assertIn("STALE", self.cli("resume", "saved.json", "--target", "changed.json",
                                       "--read-only", code=1))

    def test_wrong_platform_evidence_survives_validation_and_invalidates_changed_replay(self):
        report = self.read("failed.json")
        report["checks"][1]["environment"] = "macos"
        self.save("other.json", report)
        saved = self.cli("verify", "plan.json", "other.json", code=1)
        self.assertEqual(saved["assessment"], "BLOCKED")
        self.save("saved.json", saved)
        self.assertEqual(self.cli("validate", "saved.json"), saved)
        resume = ("resume", "saved.json", "--target", "plan.json", "--read-only", "--evidence")
        self.assertIn("windows) BLOCKED", self.cli(*resume, "other.json"))
        changed = self.read("other.json")
        changed["checks"][1].update(result="PASS", method="Launch the macOS app",
                                    observation="Window opened", source="direct", evidence="other.md#L10")
        self.save("new.json", changed)
        self.assertIn("STALE", self.cli(*resume, "new.json", code=1))
        self.save("invalid.json", dict(changed, approved=True))
        self.cli(*resume, "invalid.json", code=2)
        self.assertEqual(saved["source"]["report"], report)
        self.assertNotIn("Window closed on launch", self.cli("render", "saved.json"))
        saved["source"]["report"]["checks"][0]["result"] = "FAIL"
        saved.pop("result_id")
        saved["result_id"] = digest(saved)
        self.save("inconsistent.json", saved)
        self.cli("validate", "inconsistent.json", code=2)

    def test_legacy_verification_remains_historical_without_a_submitted_report(self):
        saved = self.cli("verify", "plan.json", "failed.json", code=1)
        saved["source"].pop("report", None)
        saved.pop("result_id")
        saved["result_id"] = digest(saved)
        self.save("old.json", saved)
        self.assertIn("Historical", self.cli("render", "old.json"))
        resume = ("resume", "old.json", "--target", "plan.json", "--read-only")
        self.assertIn("Historical", self.cli(*resume))
        self.assertIn("STALE", self.cli(*resume, "--evidence", "failed.json", code=1))

    def test_rehashing_does_not_allow_contradictions_or_coverage_loss(self):
        saved = self.cli("verify", "plan.json", "failed.json", code=1)
        saved.update(status="PASS", assessment="PASS")
        for remove_failure in (False, True):
            if remove_failure:
                saved["checks"].pop()
            saved.pop("result_id", None)
            saved["result_id"] = digest(saved)
            self.save("saved.json", saved)
            self.cli("validate", "saved.json", code=2)

    def test_dirty_worktree_and_method_remain_bound_to_plan(self):
        plan = dict(self.read("plan.json"), snapshot="worktree-23", changes=["importer.py"])
        self.save("dirty.json", plan)
        report = self.read("failed.json")
        report.update(plan_id=template(plan)["plan_id"], snapshot=plan["snapshot"])
        report["checks"][1].update(result="PASS", observation="Window visible", method="touch proof")
        self.save("ok.json", report)
        saved = self.cli("verify", "dirty.json", "ok.json")
        self.assertEqual(saved["assessment"], "PASS")
        self.assertEqual(saved["workspace"]["changes"], ["importer.py"])
        self.save("saved.json", saved)
        brief = self.cli("resume", "saved.json", "--target", "dirty.json", "--read-only")
        self.assertIn("worktree-23", brief)
        self.assertNotIn("touch proof", brief)
        self.assertIn("STALE", self.cli("resume", "saved.json", "--target", "plan.json",
                                       "--read-only", code=1))

    def test_verification_needs_explicit_workspace_even_when_clean(self):
        plan = self.read("plan.json")
        del plan["changes"]
        self.save("unknown.json", plan)
        self.assertIn("changes", self.cli("template", "unknown.json", code=2))
        self.cli("verify", "unknown.json", "failed.json", code=2)

    def test_scope_only_resume_does_not_present_saved_success_as_rechecked(self):
        self.save("result.json", self.cli(*CI))
        resume = ("resume", "result.json", "--target", "target.json", "--read-only")
        self.assertIn("Historical", self.cli(*resume))
        self.assertNotIn("Historical", self.cli(*resume, "--evidence", "run.json", "jobs.json"))

    def test_resume_requires_independent_current_permission_and_scope(self):
        out = self.cli(*CI)
        self.save("saved.json", out)
        self.cli("resume", "saved.json", "--target", "target.json", code=2)
        self.cli("resume", "saved.json", "--read-only", code=2)
        target = self.read("target.json")
        for change in ({"run": 70}, {"attempt": 3}, {"revision": "b" * 40},
                       {"repository": "other/demo"}, {"changes": ["app.py"], "snapshot": "s2"}):
            with self.subTest(change=change):
                self.save("target.json", dict(target, **change))
                stale = self.cli("resume", "saved.json", "--target", "target.json", "--read-only", code=1)
                self.assertIn("STALE", stale)
                self.assertNotIn("PASS", stale)

    def test_saved_checks_and_actions_cannot_override_proof(self):
        original = self.cli(*CI)
        def altered(path, value):
            data = json.loads(json.dumps(original))
            parent = data
            for key in path[:-1]:
                parent = parent[key]
            parent[path[-1]] = value
            self.save("saved.json", data)
        for path, value in (
            (["version"], True), (["version"], 99), (["workflow"], "investigate"),
            (["checks"], []), (["checks", 0, "result"], "FAIL"),
            (["checks", 0, "evidence"], ""), (["checks", 0, "method"], ""),
            (["source", "attempt"], 1), (["source", "revision"], "c" * 40),
            (["build"], "PASS"), (["findings"], []), (["findings", 0, "evidence"], ""),
            (["next_action"], "touch proof DO_NOT_FORWARD"), (["permission"], "owner"),
            (["prompt", "text"], "DO_NOT_FORWARD"), (["exclusions"], []),
            (["workspace", "changes"], ["../outside"]), (["boundary"], "push"),
        ):
            with self.subTest(path=path):
                altered(path, value)
                self.cli("render", "saved.json", code=2)
        self.assertEqual(assessment([]), "NOT_VERIFIED")
        self.assertEqual(assessment([{"result": "FAIL"}, {"result": "BLOCKED"}]), "FAIL")

    def test_historical_claim_cannot_skip_missing_identity(self):
        old = self.cli(*CI[:-2], "--repo", "demo/importer", "--revision", "a" * 40)
        self.assertEqual(old["assessment"], "NOT_VERIFIED")
        self.save("saved.json", old)
        self.assertIn("STALE", self.cli("resume", "saved.json", "--target", "target.json",
                                       "--read-only", code=1))


if __name__ == "__main__":
    unittest.main()
