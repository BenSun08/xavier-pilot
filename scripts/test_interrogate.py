"""A second opinion, a second path and a new observation are different kinds of support."""
import copy
import unittest

import analysis
from evidence import digest
from test_optional import Process, example, rehash


def case():
    target = example("impact/target")
    request = dict(kind="interrogate", question="Does F1 reproduce on this loader?", synthetic=True)
    agreement = dict(target_id=digest(target), criterion="AC1", expected="Reject duplicate column",
                     environment="python3", artifact="source-A", method="load", input="id,id / 7,2")
    evidence = {key: value for key, value in agreement.items() if key != "expected"}
    capture = dict(evidence, location="demo/importer.py#L6", actual="Returned only id=2", observation_id="o1")
    capture["log"] = ["09:00 loader A", capture["actual"]]
    source = dict(actor="Jo", context="fresh", kind="direct", run="r1", locator="first.log#L2", capture=capture)
    finding = dict(id="F1", author="Jo", implementer="Kim", severity="high", criterion="AC1",
                   location=capture["location"], related=[dict(id="F2", location="demo/importer.py#L11")],
                   impact="First value disappears", violation=capture["actual"],
                   agreement_id=digest(agreement), source_id=digest(source))
    witness = dict(source, actor="Lin", run="r2", locator="second.log#L2", attempt=1,
                   capture=dict(capture, observation_id="o2", log=["09:12 loader A", capture["actual"]]))
    return dict(request=request, target=target, finding=finding, agreement=agreement,
                source=source, observations=dict(attempts=[witness]))


class Interrogate(Process):
    def setUp(self):
        super().setUp()
        self.data = case()
        self.first = self.data["observations"]["attempts"][0]

    def verdict(self):
        return analysis.assess("interrogate/v1", self.data)["assessment"]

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

    def test_unsupported_claim_can_be_ruled_out_only_with_matched_contrary_evidence(self):
        self.use_negative_control()
        result = self.verdict()
        self.assertEqual(result["status"], "RULED_OUT")
        self.assertFalse(result["hold"])
        self.assertEqual(result["conditions"], self.data["agreement"])
        self.assertEqual(result["contrary"], self.first["locator"])
        self.first["capture"]["environment"] = "other"
        self.assertEqual(self.verdict()["status"], "UNCONFIRMED")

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
