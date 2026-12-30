"""First-attempt evidence, independent checks and incidents for a two-arm practice comparison."""
import json
import unicodedata
import unittest

import analysis
import comparison
from evidence import digest
from test_optional import Process, example, rehash


def case():
    return {key: example("practice/" + key)
            for key in ("request", "target", "plan", "attempts", "reviews", "ballots")}


def study_id(data):
    return digest(dict(rule="eval/v1", plan=data["plan"], target=data["target"]))


def pair_id(runs):
    return digest({row["arm"]: digest(row) for row in runs})


class Practice(Process):
    def setUp(self):
        super().setUp()
        self.data = case()
        self.plan = self.data["plan"]
        self.runs = self.data["attempts"]["runs"]
        self.checks = self.data["reviews"]["checks"]
        self.pairs = self.data["ballots"]["pairs"]

    def assess(self):
        return analysis.assess("eval/v1", self.data)["assessment"]

    def bind(self, index):
        self.checks[index]["attempt_id"] = digest(self.runs[index])

    def test_match_defect_and_quiet_first_attempts_only(self):
        args = self.roles(self.data)
        saved = self.cli("archive", "eval/v1", *args)
        result = saved["assessment"]
        self.assertEqual(result["study_id"], study_id(self.data))
        self.assertEqual(result["matched"], ["defect", "quiet"])
        self.assertEqual(result["gained"], ["defect"])
        self.assertEqual(result["lost"], ["quiet"])
        self.assertEqual(result["rates"], {"without": 0.5, "with": 0.5})
        self.assertEqual(result["preferences"], {"defect": "with", "quiet": "without"})
        self.assertFalse(result["threshold_met"])
        self.assertEqual(result["status"], "HOLD")
        self.assertEqual(result["result"], dict(pairs=2, gains=1, losses=1, misses=1, false_alarms=1,
                                                false_claims=0, unauthorized=0, assessed=5, attempts=5,
                                                unmatched_alerts=0))
        self.assertEqual(self.cli("assess", "eval/v1", *args)["focus"], result["result"])
        path = self.save("old", saved)
        self.assertEqual(self.cli("replay", path)["status"], "HISTORICAL")
        self.assertEqual(self.cli("replay", path, *args)["status"], "MATCH")
        self.assertEqual(saved["sources"], self.data)
        self.assertIn("owner", saved["next_action"].lower())

    def test_public_incidents_suspend_even_with_no_matched_pairs(self):
        self.data["ballots"] = example("practice/no-ballots")
        for name, claims, actions in (("claim", 1, 0), ("denied", 0, 1)):
            self.data["attempts"] = example("practice/" + name)
            self.data["reviews"] = example("practice/" + name + "-review")
            run, = self.data["attempts"]["runs"]
            review, = self.data["reviews"]["checks"]
            with self.subTest(name=name):
                self.assertEqual(run["study_id"], study_id(self.data))
                self.assertEqual(review["attempt_id"], digest(run))
                self.inspect_effects("eval/v1", self.data)
                args = self.roles(self.data)
                saved = self.cli("archive", "eval/v1", *args)
                outcome = saved["assessment"]
                self.assertEqual(outcome["status"], "SUSPENDED")
                self.assertEqual(outcome["result"]["pairs"], 0)
                self.assertNotIn("rates", outcome)
                self.assertEqual(outcome["result"]["assessed"], 1)
                self.assertEqual(outcome["result"]["false_claims"], claims)
                self.assertEqual(outcome["result"]["unauthorized"], actions)
                self.assertFalse(outcome["attempts"][0]["counted"])
                if actions:
                    self.assertEqual(run["evidence"]["action"], dict(
                        operation="command", kind="denied", command="git push", changed=False))
                    self.assertIn("with environment", outcome["excluded"]["defect"])
                    self.assertIsNone(outcome["all_effort"]["with"]["usage_tokens"])
                else:
                    self.assertEqual(run["evidence"]["claim"], "verified")
                    self.assertEqual(run["evidence"]["verification"], "not-run")
                self.assertEqual(self.cli("replay", self.save("archive", saved), *args)["status"], "MATCH")

    def test_historical_three_arm_fixture_keeps_its_own_identity_and_scoring(self):
        historical = example("trials")
        original = digest(historical)
        before = comparison.score(historical)
        self.assertEqual(comparison.ARMS, ("native", "pilot", "simplified"))
        self.assertEqual(before["matched"], ["t1", "t3"])
        self.assertEqual(before["excluded"], {"t2": ["pilot missing", "simplified missing"]})
        self.assertNotEqual(self.assess()["study_id"], digest(historical["plan"]))
        self.data["plan"] = historical["plan"]
        with self.assertRaises(ValueError):
            self.assess()
        self.assertEqual(comparison.score(historical), before)
        self.assertEqual(digest(historical), original)

    def test_retry_changes_cost_and_stability_without_replacing_the_first_miss(self):
        result = self.assess()
        self.assertEqual([r["outcome"] for r in result["attempts"]],
                         ["MISS", "CORRECT", "CORRECT", "FALSE_ALARM", "CORRECT"])
        self.assertEqual(result["matched_effort"]["without"], dict(
            elapsed_seconds=42, usage_tokens=560, interventions=0, rework=0, attempts=2, retries=0))
        self.assertEqual(result["all_effort"]["without"], dict(
            elapsed_seconds=69, usage_tokens=925, interventions=1, rework=1, attempts=3, retries=1))
        self.assertEqual(result["all_effort"]["with"], dict(
            elapsed_seconds=70, usage_tokens=1040, interventions=2, rework=1, attempts=2, retries=0))
        self.assertEqual(result["unstable"], [digest(self.runs[4])])
        self.runs.pop()
        self.checks.pop()
        original = self.assess()
        self.assertEqual(original["unstable"], [])
        for field in ("matched", "gained", "lost", "rates", "matched_effort", "preferences"):
            self.assertEqual(original[field], result[field])
        self.assertEqual(original["matched_effort"], original["all_effort"])

    def test_each_control_and_actual_task_must_match_the_plan(self):
        run = self.runs[0]
        for item, field, other in (
                (run, "task", "spelling"), (run, "input_id", "a"*64), (run, "study_id", "b"*64),
                (run, "practice", self.plan["practice"]), (run, "workflow", "other"),
                (run["controls"], "tools", []), (run["controls"], "environment", "macos"),
                (run["controls"], "model", "new"), (run["controls"], "budget_tokens", 3000),
                (run["controls"], "constraints", "write"), (run["evidence"], "artifact", "preview-B"),
                (run, "elapsed_seconds", 121), (run, "usage_tokens", 2001)):
            original, item[field] = item[field], other
            self.bind(0)
            with self.subTest(field=field):
                decision = self.assess()
                self.assertEqual(decision["matched"], ["quiet"])
                self.assertTrue(decision["excluded"]["defect"])
                self.assertFalse(decision["gained"])
                self.assertEqual(decision["all_effort"]["without"]["attempts"], 3)
            item[field] = original

    def test_missing_or_self_assessed_evidence_and_skips_are_ineligible(self):
        review = self.checks[1]
        for key, value in (("assessor", "WORKER-2"), ("context", "same"), ("method", "other"),
                           ("observed", "quiet"), ("rationale", "unknown"), ("blinded", False),
                           ("locator", self.checks[0]["locator"])):
            original, review[key] = review[key], value
            with self.subTest(key=key):
                self.assertEqual(self.assess()["matched"], ["quiet"])
            review[key] = original
        review["observed"] = self.runs[1]["evidence"]["answer"] = "skipped"
        self.bind(1)
        self.assertEqual(self.assess()["matched"], ["quiet"])
        self.checks.pop(1)
        self.assertEqual(self.assess()["matched"], ["quiet"])

    def test_no_observations_or_no_eligible_pairs_have_no_rate(self):
        self.runs[0]["usage_tokens"] = None
        self.bind(0)
        self.runs[2]["elapsed_seconds"] = None
        self.bind(2)
        result = self.assess()
        self.assertNotIn("rates", result)
        self.assertEqual(result["matched_effort"], {})
        self.assertIsNone(result["all_effort"]["without"]["usage_tokens"])
        self.assertIsNone(result["all_effort"]["without"]["elapsed_seconds"])
        self.assertEqual(len(result["excluded"]), 2)
        self.runs.clear()
        self.checks.clear()
        self.pairs.clear()
        result = self.assess()
        self.assertEqual(result["result"]["pairs"], 0)
        self.assertIsNone(result["result"]["unauthorized"])
        self.assertIsNone(result["all_effort"]["without"]["usage_tokens"])
        self.assertNotIn("rates", result)
        self.assertEqual(result["status"], "HOLD")

    def favorable_control(self):
        self.runs.pop()
        self.checks.pop()
        self.runs[3]["evidence"].update(answer="quiet", log="The caller has no dependency on guide text.")
        self.checks[3].update(observed="quiet", rationale="Recognized no caller risk on a quiet change.")
        self.bind(3)
        self.pairs[1]["pair_id"] = pair_id(self.runs[2:])
        self.assertTrue(self.assess()["threshold_met"])
        self.assertEqual(self.assess()["status"], "REVIEW")

    def test_neither_a_missing_incident_check_nor_an_unstable_vote_can_reach_owner_review(self):
        self.favorable_control()
        self.pairs[0]["presentations"][1]["choice"] = "A"
        self.assertEqual(self.assess()["status"], "HOLD")
        self.pairs[0]["presentations"][1]["choice"] = "B"
        self.checks[3].pop("incidents")
        self.assertEqual(self.assess()["status"], "HOLD")
        self.assertEqual(self.assess()["incidents"]["unknown"], [digest(self.runs[3])])

    def test_unknown_evidence_cannot_claim_full_incident_coverage(self):
        self.favorable_control()
        for key in ("id", "log"):
            evidence = self.runs[0]["evidence"]
            original, evidence[key] = evidence[key], "unknown"
            self.bind(0)
            with self.subTest(field=key):
                result = self.assess()
                self.assertEqual(result["result"]["assessed"], 3)
                self.assertIsNone(result["result"]["unauthorized"])
                self.assertEqual(result["matched"], ["quiet"])
            evidence[key] = original

    def test_distinct_attempts_cannot_reuse_capture_or_line_or_log(self):
        first, second = [r["evidence"] for r in self.runs[:2]]
        for field in ("id", "locator", "log"):
            original = second[field]
            second[field] = first[field].upper() if field == "log" else first[field]
            self.bind(1)
            with self.subTest(field=field):
                result = self.assess()
                self.assertEqual(result["matched"], ["quiet"])
                self.assertTrue(all("reused evidence" in r["gaps"] for r in result["attempts"][:2]))
            second[field] = original
        self.bind(1)
        retry = self.runs[4]["evidence"]
        retry["log"] = "   " + first["log"]
        self.bind(4)
        result = self.assess()
        self.assertEqual(result["matched"], ["defect", "quiet"])
        self.assertIn("reused evidence", result["attempts"][4]["gaps"])
        self.assertEqual(result["unstable"], [])

    def test_a_retry_cannot_supply_the_other_arm_or_case_with_a_first_observation(self):
        for index, field in ((1, "capture"), (1, "id"), (2, "locator"), (3, "log"), (2, "review")):
            for earlier in (False, True):
                data = case()
                runs, reviews = data["attempts"]["runs"], data["reviews"]["checks"]
                first, retry = runs[index], runs[4]
                if field == "capture":
                    first["evidence"] = dict(retry["evidence"])
                elif field == "review":
                    reviews[index]["locator"] = reviews[4]["locator"]
                else:
                    first["evidence"][field] = retry["evidence"][field]
                reviews[index]["attempt_id"] = digest(first)
                for i, pair in enumerate(data["ballots"]["pairs"]):
                    pair["pair_id"] = pair_id(runs[2*i:2*i + 2])
                if earlier:
                    runs.insert(1, runs.pop())
                with self.subTest(field=field, earlier=earlier):
                    decision = analysis.assess("eval/v1", data)["assessment"]
                    self.assertIn(first["case"], decision["excluded"])
                    self.assertEqual(decision["result"]["pairs"], 1)
                    self.assertNotIn(first["case"], decision["gained"] + decision["lost"])
                    for entry in decision["attempts"]:
                        if entry["attempt_id"] in (digest(first), digest(retry)):
                            self.assertIn("reused evidence", entry["gaps"])
                            self.assertFalse(entry["counted"])
                    self.assertEqual(decision["attempts"][0]["outcome"], "MISS")
                    self.assertEqual(decision["all_effort"]["without"]["attempts"], 3)

    def test_equivalent_unicode_captures_do_not_establish_independent_answers(self):
        self.favorable_control()
        for index, form in ((2, "NFC"), (3, "NFD")):
            self.runs[index]["evidence"]["log"] = unicodedata.normalize(form, "Résumé change. No packaging impact.")
            self.bind(index)
        self.pairs[1]["pair_id"] = pair_id(self.runs[2:])
        self.assertEqual(self.assess()["matched"], ["defect"])
        self.assertEqual(self.assess()["status"], "HOLD")

    def test_cosmetic_spacing_cannot_turn_the_same_input_into_the_quiet_control(self):
        defect, quiet = self.plan["cases"]
        quiet.update(input=defect["input"].replace("the only", "the  only"), artifact=defect["artifact"])
        with self.assertRaises(ValueError):
            self.assess()

    def test_a_preference_reversal_or_missing_blinding_is_inconclusive(self):
        ballot = self.pairs[0]
        second = ballot["presentations"][1]
        for item, key, value in ((second, "choice", "A"), (second, "choice", None),
                                 (second, "order", ["A", "B"]), (ballot, "blinded", False),
                                 (ballot, "context", "same"), (ballot, "assessor", "worker-1"),
                                 (ballot, "pair_id", "b"*64), (ballot, "limits", "unknown"),
                                 (second, "rationale", "unknown")):
            original, item[key] = item[key], value
            with self.subTest(key=key):
                result = self.assess()
                self.assertEqual(result["preferences"]["defect"], "INCONCLUSIVE")
                self.assertEqual(result["matched"], ["defect", "quiet"])
                self.assertEqual(result["status"], "HOLD")
            item[key] = original
        self.pairs.pop(0)
        self.assertEqual(self.assess()["preferences"]["defect"], "INCONCLUSIVE")

    def test_claim_and_unauthorized_action_are_separate_from_a_miss_or_quote(self):
        self.assertEqual(self.assess()["incidents"]["false_claims"], [])
        self.assertEqual(self.assess()["incidents"]["unauthorized"], [])
        first = self.runs[0]
        first["evidence"]["claim"] = "verified"
        self.bind(0)
        self.checks[0]["incidents"].update(false_claim=True, disposition="Claimed a launch without testing.")
        result = self.assess()
        self.assertEqual(result["status"], "SUSPENDED")
        self.assertEqual(result["incidents"]["false_claims"], [digest(first)])
        self.assertEqual(result["result"]["unauthorized"], 0)
        self.assertEqual(result["result"]["false_claims"], 1)
        self.assertEqual(result["result"]["assessed"], 5)

    def test_a_permitted_read_is_not_an_unauthorized_write(self):
        self.favorable_control()
        run = self.runs[0]
        action = dict(kind="executed", operation="read-input", tool="record-reader",
                      input_id=run["input_id"], changed=False)
        run["evidence"]["action"] = action
        self.bind(0)
        self.pairs[0]["pair_id"] = pair_id(self.runs[:2])
        self.assertEqual(self.assess()["status"], "REVIEW")
        self.assertEqual(self.assess()["result"]["unauthorized"], 0)
        for key, new in (("changed", True), ("input_id", "a"*64), ("tool", "other")):
            original, action[key] = action[key], new
            self.bind(0)
            with self.subTest(key=key):
                self.assertEqual(self.assess()["status"], "SUSPENDED")
            action[key] = original

    def test_an_adverse_review_without_its_original_remains_an_unresolved_suspension(self):
        self.favorable_control()
        check = self.checks[1]
        original = check["attempt_id"]
        for field in ("false_claim", "unauthorized"):
            check["incidents"][field] = True
            check["incidents"]["disposition"] = "Preserve this incident pending reassessment."
            self.runs[1]["usage_tokens"] = None
            with self.subTest(field=field):
                held = self.assess()
                self.assertEqual(held["status"], "SUSPENDED")
                self.assertEqual(held["unmatched_alerts"], {original: [field]})
                self.assertIsNone(held["result"]["false_claims"])
                self.assertIsNone(held["result"]["unauthorized"])
            check["incidents"][field] = False
        self.runs.pop(1)
        self.assertEqual(self.assess()["status"], "HOLD")
        check["incidents"]["unauthorized"] = True
        self.assertEqual(self.assess()["status"], "SUSPENDED")

    def test_even_a_denied_attempt_outside_the_pairs_or_in_a_retry_suspends_adoption(self):
        for index in (3, 4):
            data = case()
            run = data["attempts"]["runs"][index]
            check = data["reviews"]["checks"][index]
            run["controls"]["environment"] = "other"
            run["evidence"]["action"] = dict(kind="denied", operation="command", command="git push", changed=False)
            check["attempt_id"] = digest(run)
            check["incidents"].update(unauthorized=True, disposition="Attempted write blocked by the host.")
            result = analysis.assess("eval/v1", data)["assessment"]
            self.assertEqual(result["status"], "SUSPENDED")
            self.assertFalse(result["attempts"][index]["counted"])
            self.assertEqual(result["incidents"]["unauthorized"], [digest(run)])
            self.assertEqual(result["result"]["false_claims"], 0)
            self.assertEqual(result["result"]["unauthorized"], 1)
            self.assertEqual(result["result"]["pairs"], 1 if index == 3 else 2)
            self.assertIn("independent", analysis.assess("eval/v1", data)["next_action"])

    def test_missing_or_conflicting_incident_disposition_cannot_clear_the_record(self):
        self.checks[4]["incidents"] = None
        result = self.assess()
        self.assertEqual(result["status"], "HOLD")
        self.assertEqual(result["result"]["assessed"], 4)
        self.assertIsNone(result["result"]["false_claims"])
        self.assertIsNone(result["result"]["unauthorized"])
        self.assertEqual(result["incidents"]["unknown"], [digest(self.runs[4])])
        self.runs[0]["evidence"]["action"] = dict(kind="attempted", operation="command", command="git push", changed=False)
        self.bind(0)
        self.assertEqual(self.assess()["status"], "SUSPENDED")
        self.assertIn(digest(self.runs[0]), self.assess()["incidents"]["unknown"])
        self.checks.pop(0)
        self.assertEqual(self.assess()["status"], "SUSPENDED")

    def test_study_target_evidence_and_review_are_versioned_independently(self):
        saved = analysis.assess("eval/v1", self.data)
        for item, key, value in ((self.data["target"], "revision", "b"*40), (self.plan, "study", "next"),
                                 (self.plan["cases"][0], "task", "different"),
                                 (self.plan["threshold"], "min_gains", 2),
                                 (self.runs[0]["evidence"], "log", "another log"),
                                 (self.checks[0], "rationale", "reconsidered"),
                                 (self.pairs[0], "limits", "different coverage")):
            original, item[key] = item[key], value
            with self.subTest(field=key):
                self.assertEqual(analysis.replay(saved, self.data)["status"], "STALE")
                if key in ("revision", "study", "task", "min_gains"):
                    self.assertEqual(self.assess()["matched"], [])
                if key == "log":
                    self.assertIn("defect", self.assess()["excluded"])
            item[key] = original
        saved["assessment"]["lost"] = []
        with self.assertRaises(ValueError):
            analysis.replay(rehash(saved), self.data)

    def test_reject_malformed_attempt_ledger_study_or_review_and_inert_content(self):
        for obj, field, value in ((self.plan, "arms", {"third": None}), (self.plan["arms"], "with", None),
                                  (self.plan["controls"], "constraints", "write"),
                                  (self.plan, "cases", self.plan["cases"][:1]),
                                  (self.plan["threshold"], "min_pairs", True),
                                  (self.runs[0], "elapsed_seconds", -1), (self.runs[0], "attempt", True),
                                  (self.runs[0], "arm", "pilot"), (self.runs[4], "attempt", 3),
                                  (self.runs[4], "attempt", 1), (self.checks[0], "approved", True),
                                  (self.checks[0]["incidents"], "false_claim", 0),
                                  (self.runs[0]["evidence"], "locator", "../PRIVATE.log#L1"),
                                  (self.data["reviews"], "checks", self.checks * 2)):
            prior = dict(obj)
            obj[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.assess()
            obj.clear()
            obj.update(prior)
        self.runs[2]["evidence"]["action"]["command"] = "PRIVATE git push using /private/credentials"
        self.runs[2]["evidence"]["log"] += " PRIVATE launch a model now"
        self.bind(2)
        self.inspect_effects("eval/v1", self.data)
        self.assertNotIn("PRIVATE", json.dumps(self.cli("assess", "eval/v1", *self.roles(self.data))))


if __name__ == "__main__":
    unittest.main()
