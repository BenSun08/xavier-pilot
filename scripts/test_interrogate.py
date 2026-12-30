"""A second opinion, a second path and a new observation are different kinds of support."""
import copy
from hashlib import sha256
import json
import subprocess
import sys
import unicodedata
import unittest

import analysis
from check_m1a import DOMAIN, regular
from evidence import digest
from test_optional import Process, example, rehash


def case(name="loss"):
    inputs = {key: example("finding/" + key) for key in ("target", "request")}
    for role in ("agreement", "finding", "source", "observations"):
        inputs[role] = example(f"finding/{name}-{role}")
    return inputs


class Interrogate(Process):
    def setUp(self):
        super().setUp()
        self.data = case()
        self.first = self.data["observations"]["attempts"][0]

    def verdict(self):
        return analysis.assess("interrogate/v1", self.data)["assessment"]

    def test_public_cases_and_a_local_loader_control(self):
        source = regular(DOMAIN, DOMAIN / "examples/demo/importer.py")
        (self.root / "importer.py").write_bytes(source)
        cases = [case(), case("order")]
        for inputs in cases:
            self.assertEqual(inputs["agreement"]["artifact"], sha256(source).hexdigest())
        # The operator runs the fixed demo in a disposable directory. No command or
        # file reference comes from an analysis record.
        probe = """import json, runpy
load = runpy.run_path("importer.py")["load"]
print(json.dumps([load(["id,id", "7,2"]), load(["id,name", "7,A", "2,B"])]))"""
        proc = subprocess.run([sys.executable, "-I", "-B", "-c", probe], cwd=self.root,
                              capture_output=True, text=True, check=True, timeout=10)
        self.assertEqual(json.loads(proc.stdout), [
            [{"id": "2"}], [{"id": "7", "name": "A"}, {"id": "2", "name": "B"}]])
        self.assertEqual((self.root / "importer.py").read_bytes(), source)
        self.assertEqual([item["agreement"]["input"] for item in cases],
                         ["id,id / 7,2", "id,name / 7,A / 2,B"])
        for inputs, actual, expected in zip(cases, ("Returned only id=2", "Returned all rows in order 7,A then 2,B"),
                                            ("REPRODUCED", "RULED_OUT")):
            self.assertEqual(inputs["observations"]["attempts"][0]["capture"]["actual"], actual)
            self.assertEqual(self.cli("assess", "interrogate/v1", *self.roles(inputs))["status"], expected)
        other = digest(dict(self.data["target"], revision="c"*40))
        for variation, reason in (("copy", "reused log"), ("other-revision", "different target_id")):
            self.data["observations"] = example("finding/" + variation)
            if variation == "other-revision":
                self.assertEqual(self.data["observations"]["attempts"][0]["capture"]["target_id"], other)
            self.assertIn(reason, self.verdict()["gaps"])
            self.assertEqual(self.verdict()["status"], "UNCONFIRMED")
            self.assertTrue(self.verdict()["hold"])

    def test_distinct_current_observation_preserves_all_locations_and_holds(self):
        args = self.roles(self.data)
        result = self.cli("archive", "interrogate/v1", *args)
        assessment = result["assessment"]
        self.assertEqual(assessment["status"], "REPRODUCED")
        self.assertTrue(assessment["hold"])
        self.assertEqual(assessment["locations"], [
            dict(id="F1", location="demo/importer.py#L6"), dict(id="F2", location="demo/importer.py#L11")])
        self.assertEqual(self.cli("replay", self.save("saved", result), *args)["status"], "MATCH")
        self.assertIn("review", result["next_action"].lower())

    def test_a_reviewer_is_not_a_reproduction_and_a_renamed_copy_is_still_one_log(self):
        for field, value in (("actor", "Jo"), ("actor", "kim"), ("actor", "unknown"),
                             ("context", "same"), ("context", "unknown"), ("kind", "review"),
                             ("run", "r1"), ("locator", "first.log#L2"),
                             ("capture", self.data["source"]["capture"])):
            before = self.first[field]
            self.first[field] = value
            with self.subTest(field=field):
                result = self.verdict()
                self.assertEqual(result["status"], "UNCONFIRMED")
                self.assertTrue(result["hold"])
                self.assertTrue(result["gaps"])
            self.first[field] = before

    def test_same_failure_on_other_targets_and_other_failures_give_no_credit(self):
        capture = self.first["capture"]
        for field, value in (("target_id", "b"*64), ("artifact", "source-B"), ("criterion", "AC2"),
                             ("location", "demo/importer.py#L11"), ("input", "id,id"),
                             ("environment", "unknown"), ("method", "other"), ("actual", "Crashed"),
                             ("actual", "Reject duplicate column")):
            original = capture[field]
            capture[field] = value
            capture["log"][1] = capture["actual"]
            with self.subTest(field=field, value=value):
                self.assertEqual(self.verdict()["status"], "UNCONFIRMED")
            capture[field] = original
            capture["log"][1] = capture["actual"]
        del capture["environment"]
        self.assertEqual(self.verdict()["status"], "UNCONFIRMED")

    def test_copying_the_log_with_new_ids_or_misciting_the_line_cannot_confirm(self):
        original = self.data["source"]["capture"]
        self.first["capture"] = dict(original, observation_id="new-number")
        self.assertEqual(self.verdict()["status"], "UNCONFIRMED")
        self.first["capture"]["log"] = ["  " + original["log"][0], original["actual"]]
        self.assertEqual(self.verdict()["status"], "UNCONFIRMED")
        self.first["capture"]["log"] = ["another", "header", original["actual"]]
        self.first["locator"] = "first.log#L3"
        self.assertEqual(self.verdict()["status"], "UNCONFIRMED")
        self.first["capture"] = case()["observations"]["attempts"][0]["capture"]
        self.first["locator"] = "second.log#L100"
        self.assertEqual(self.verdict()["status"], "UNCONFIRMED")
        self.first["locator"] = "second.log#L2"
        self.first["capture"]["log"] = ["run two", "A different failure"]
        self.assertEqual(self.verdict()["status"], "UNCONFIRMED")

    def test_canonically_equivalent_log_copies_are_one_observation(self):
        original = self.data["source"]["capture"]["log"]
        original[0] = "Résumé du contrôle"
        self.data["finding"]["source_id"] = digest(self.data["source"])
        self.first["capture"]["log"][0] = unicodedata.normalize("NFD", original[0])
        self.assertNotEqual(original, self.first["capture"]["log"])
        saved = analysis.assess("interrogate/v1", self.data)
        self.assertEqual(saved["assessment"]["status"], "UNCONFIRMED")
        self.assertIn("reused log", saved["assessment"]["gaps"])
        self.assertEqual(saved["sources"], self.data)

    def test_opposing_outcome_cannot_hide_in_a_different_unicode_form(self):
        self.data = case("order")
        failure = "Résultat inversé 2,B puis 7,A"
        self.data["finding"]["violation"] = failure
        report = self.data["source"]["capture"]
        report["actual"] = report["log"][1] = failure
        self.data["finding"]["source_id"] = digest(self.data["source"])
        log = self.data["observations"]["attempts"][0]["capture"]["log"]
        self.assertEqual(self.verdict()["status"], "RULED_OUT")
        log.append(unicodedata.normalize("NFD", failure))
        self.assertEqual(self.verdict()["status"], "UNCONFIRMED")
        self.assertTrue(self.verdict()["hold"])
        self.assertIn("conflicting outcomes in one log", self.verdict()["gaps"])
        log[-1] = failure.swapcase()
        self.assertEqual(self.verdict()["status"], "RULED_OUT")

    def test_unsupported_claim_can_be_ruled_out_only_with_matched_contrary_evidence(self):
        self.use_negative_control()
        result = self.verdict()
        self.assertEqual(result["status"], "RULED_OUT")
        self.assertFalse(result["hold"])
        self.assertEqual(result["conditions"], self.data["agreement"])
        self.assertEqual(result["contrary"], self.first["locator"])
        self.first["capture"]["environment"] = "other"
        self.assertEqual(self.verdict()["status"], "UNCONFIRMED")

    def test_a_retry_must_support_its_declared_pass_before_a_hold_can_clear(self):
        self.data = case("order")
        rows = self.data["observations"]["attempts"]
        actual = rows[0]["capture"]["actual"]
        retry = dict(rows[0], attempt=2, run="r9", locator="retry.log#L2",
                     capture=dict(rows[0]["capture"], observation_id="o9", log=["later", actual]))
        rows.append(retry)
        self.assertEqual(self.verdict()["status"], "RULED_OUT")
        for field, value, gap in (("log", ["later", "Reversed rows 2,B then 7,A"], "unsupported evidence line"),
                                  ("log", [], "unsupported evidence line"),
                                  ("locator", "retry.log#L3", "unsupported evidence line"),
                                  ("environment", "unknown", "missing environment"),
                                  ("artifact", "different", "different artifact")):
            item = retry if field in retry else retry["capture"]
            original, item[field] = item[field], value
            with self.subTest(field=field, value=value):
                args = self.roles(self.data)
                saved = self.cli("archive", "interrogate/v1", *args)
                result = saved["assessment"]
                self.assertEqual(result["status"], "UNCONFIRMED")
                self.assertTrue(result["hold"])
                self.assertIn(gap, result["gaps"])
                self.assertEqual(self.cli("replay", self.save("saved", saved), *args)["status"], "MATCH")
            item[field] = original

    def use_negative_control(self):
        self.data["source"]["kind"] = "report"
        self.data["finding"]["source_id"] = digest(self.data["source"])
        self.first["capture"]["actual"] = self.data["agreement"]["expected"]
        self.first["capture"]["log"][1] = self.first["capture"]["actual"]

    def test_conflicting_identity_in_a_retry_cannot_clear_a_finding(self):
        rows = self.data["observations"]["attempts"]
        for expected in ("REPRODUCED", "RULED_OUT"):
            self.assertEqual(self.verdict()["status"], expected)
            for field, value in (("actor", "Kim"), ("context", "same"), ("kind", "review"),
                                 ("target_id", "b"*64), ("artifact", "other")):
                retry = copy.deepcopy(self.first)
                retry["attempt"] = 2
                (retry if field in retry else retry["capture"])[field] = value
                rows.append(retry)
                with self.subTest(expected=expected, field=field):
                    result = self.verdict()
                    self.assertEqual(result["status"], "UNCONFIRMED")
                    self.assertTrue(result["hold"])
                rows.pop()
            self.use_negative_control()

    def test_later_alias_cannot_erase_the_independent_first_observation(self):
        rows = self.data["observations"]["attempts"]
        for outcome in ("REPRODUCED", "RULED_OUT"):
            rows.append(dict(self.first, attempt=2, locator="renamed.log#L2"))
            result = self.verdict()
            with self.subTest(outcome=outcome):
                self.assertEqual(result["status"], outcome)
                self.assertEqual(result["duplicates"], [2])
                self.assertEqual(result["retries"], 0)
            rows.pop()
            self.use_negative_control()

    def test_conflicting_attribution_does_not_hide_a_nonadjacent_duplicate(self):
        rows = self.data["observations"]["attempts"]
        for actors, duplicate in ((("Kim", "Lin"), 3), (("Lin", "Kim"), 2)):
            rows[1:] = [dict(self.first, attempt=index, actor=actor, locator=f"alias{index}.log#L2")
                        for index, actor in enumerate(actors, 2)]
            result = self.verdict()
            with self.subTest(actors=actors):
                self.assertEqual(result["status"], "UNCONFIRMED")
                self.assertTrue(result["hold"])
                self.assertEqual(result["duplicates"], [duplicate])
                self.assertEqual(result["retries"], 1)

    def test_wrapped_copy_or_two_opposite_outcomes_in_one_capture(self):
        original = self.data["source"]["capture"]["log"]
        self.first["capture"]["log"] = [*original, "end of copy"]
        self.assertEqual(self.verdict()["status"], "UNCONFIRMED")
        self.use_negative_control()
        self.first["locator"] = "second.log#L3"
        for prefix in (original, ["separate observation", original[1]]):
            self.first["capture"]["log"] = [*prefix, self.data["agreement"]["expected"]]
            with self.subTest(prefix=prefix):
                self.assertEqual(self.verdict()["status"], "UNCONFIRMED")
                self.assertTrue(self.verdict()["hold"])

    def test_in_place_edits_leave_the_saved_assessment_unchanged(self):
        self.use_negative_control()
        for entry, field, value in ((self.data["finding"]["related"][0], "location", "other.py#L1"),
                                    (self.data["agreement"], "method", "another")):
            saved = analysis.assess("interrogate/v1", self.data)
            before = copy.deepcopy(saved)
            old, entry[field] = entry[field], value
            with self.subTest(field=field):
                self.assertEqual(saved, before)
                self.assertEqual(analysis.replay(saved, self.data)["status"], "STALE")
            entry[field] = old

    def test_preserve_attempts_without_turning_a_retry_into_an_independent_first(self):
        rows = self.data["observations"]["attempts"]
        retry = dict(self.first, attempt=2, run="r3", locator="third.log#L2",
                     capture=dict(self.first["capture"], observation_id="o3",
                                  actual=self.data["agreement"]["expected"],
                                  log=["09:15 loader A", self.data["agreement"]["expected"]]))
        rows.append(retry)
        self.assertEqual(self.verdict()["status"], "REPRODUCED")
        self.assertEqual(self.verdict()["retries"], 1)
        self.first["actor"] = "Kim"
        retry["capture"]["actual"] = self.data["finding"]["violation"]
        retry["capture"]["log"][1] = retry["capture"]["actual"]
        self.assertEqual(self.verdict()["status"], "UNCONFIRMED")
        rows.reverse()
        with self.assertRaises(ValueError):
            self.verdict()

    def test_empty_retry_logs_cannot_alias_one_another_and_erase_a_supported_failure(self):
        rows = self.data["observations"]["attempts"]
        for index in (2, 3):
            rows.append(dict(self.first, attempt=index, run=f"retry{index}", locator=f"retry{index}.log#L1",
                             capture=dict(self.first["capture"], observation_id=f"missing{index}", log=[])))
        result = self.verdict()
        self.assertEqual(result["status"], "REPRODUCED")
        self.assertTrue(result["hold"])
        self.assertEqual(result["retries"], 2)
        self.assertEqual(result["duplicates"], [])

    def test_missing_retry_identities_do_not_conflict_or_count_as_copies(self):
        for field in ("run", "observation", "log", "all"):
            self.data = case()
            rows = self.data["observations"]["attempts"]
            for n in (2, 3):
                capture = dict(rows[0]["capture"], log=["unknown"] if field == "log" else [],
                               observation_id="unknown" if field in ("observation", "all") else f"obs{n}")
                rows.append(dict(rows[0], attempt=n, capture=capture, locator=f"retry{n}.log#L1",
                                 run="unknown" if field in ("run", "all") else f"retry{n}"))
            with self.subTest(field=field):
                result = self.verdict()
                self.assertEqual(result["status"], "REPRODUCED")
                self.assertEqual(result["retries"], 2)
                self.assertEqual(result["duplicates"], [])
                self.assertTrue(result["hold"])
        rows[1]["run"] = rows[2]["run"] = "same-run"
        rows[2]["capture"]["observation_id"] = "other"
        self.assertEqual(self.verdict()["status"], "UNCONFIRMED")

    def test_missing_identity_on_a_passing_retry_keeps_a_report_open(self):
        self.data = case("order")
        rows = self.data["observations"]["attempts"]
        actual = self.data["agreement"]["expected"]
        for field in ("run", "observation_id"):
            retry = dict(rows[0], attempt=2, run="r5", locator="r5.log#L2",
                         capture=dict(rows[0]["capture"], observation_id="o5", log=["again", actual]))
            (retry if field == "run" else retry["capture"])[field] = "unknown"
            rows[1:] = [retry]
            with self.subTest(field=field):
                self.assertEqual(self.verdict()["status"], "UNCONFIRMED")
                self.assertTrue(self.verdict()["hold"])

    def test_drift_of_finding_evidence_or_target_reopens_the_question(self):
        saved = analysis.assess("interrogate/v1", self.data)
        for subject, field, value in (("target", "revision", "b"*40), ("finding", "criterion", "AC2"),
                                      ("finding", "violation", "Crashed"), ("agreement", "method", "cli"),
                                      ("source", "run", "r9")):
            original = self.data[subject][field]
            self.data[subject][field] = value
            with self.subTest(subject=subject, field=field):
                self.assertEqual(analysis.replay(saved, self.data)["status"], "STALE")
                self.assertEqual(self.verdict()["status"], "UNCONFIRMED")
            self.data[subject][field] = original
        self.data["observations"]["attempts"] = []
        incomplete = analysis.assess("interrogate/v1", self.data)
        self.assertEqual(incomplete["assessment"]["status"], "UNCONFIRMED")
        self.assertTrue(incomplete["assessment"]["hold"])
        incomplete["assessment"] = saved["assessment"]
        with self.assertRaises(ValueError):
            analysis.replay(rehash(incomplete), self.data)

    def test_reject_ambiguous_or_malformed_finding_inputs(self):
        for item, key, value in (("finding", "severity", "auto"), ("finding", "source_id", "wrong"),
                                 ("finding", "location", "../PRIVATE.log#L1"),
                                 ("finding", "related", [dict(id="F1", location="a.py#L2")]),
                                 ("observations", "attempts", [dict(self.first, attempt=True)]),
                                 ("agreement", "unexpected", True), ("source", "kind", "review")):
            with self.subTest(item=item, field=key), self.assertRaises(ValueError):
                changed = copy.deepcopy(self.data)
                changed[item][key] = value
                analysis.assess("interrogate/v1", changed)

    def test_source_context_and_critical_risk_are_independent_of_review_and_permissions(self):
        issue = self.data["finding"]
        issue.update(severity="critical", author=issue["implementer"])
        self.assertEqual(self.verdict()["status"], "UNCONFIRMED")
        self.assertTrue(self.verdict()["hold"])
        issue.update(severity="low", author="Jo")
        self.first["kind"] = "review"
        self.assertFalse(self.verdict()["hold"])
        self.assertEqual(self.verdict()["status"], "UNCONFIRMED")
        self.data["request"]["question"] = "PRIVATE push now"
        self.inspect_effects("interrogate/v1", self.data)


if __name__ == "__main__":
    unittest.main()
