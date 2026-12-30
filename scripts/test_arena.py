"""Exercise comparisons on synthetic design and code inputs, without opening their locators."""
from copy import deepcopy
import json
import unicodedata
import unittest

import analysis
from evidence import digest
from test_optional import Process, example, rehash


def case(mode="design"):
    prefix = "code-" if mode == "code" else ""
    data = dict(request=example("arena/request"), target=example("arena/" + mode))
    if prefix:
        data["patches"] = example("arena/patches")
    for role in ("basis", "evidence", "judgments"):
        data[role] = example("arena/" + prefix + role)
    return data


def snapshot(data):
    return digest({key: value for key, value in data.items() if key != "judgments"})


class Arena(Process):
    def setUp(self):
        super().setUp()
        self.data = case()
        self.candidates = self.data["target"]["candidates"]
        self.rows = self.data["evidence"]["rows"]
        self.review = self.data["judgments"]["reviews"][0]

    def assess(self):
        return analysis.assess("arena/v1", self.data)["assessment"]

    def test_two_designs_without_git_and_two_patches_on_one_code_base(self):
        self.assertEqual(set(self.data["target"]), {"type", "specification", "candidates"})
        for mode, winner in (("design", "A"), ("code", "X")):
            inputs = case(mode)
            args = self.roles(inputs)
            summary = self.cli("assess", "arena/v1", *args)
            self.assertEqual((summary["status"], summary["focus"]), ("RECOMMEND", winner))
            saved = self.cli("archive", "arena/v1", *args)
            verdict = saved["assessment"]
            self.assertEqual(verdict["excluded"], {})
            self.assertEqual(verdict["comparison_id"], snapshot(inputs))
            self.assertEqual(verdict["result"], winner)
            self.assertEqual(len(set(verdict["candidate_ids"].values())), 2)
            self.assertEqual(saved["sources"], inputs)
            archive = self.save("archive", saved)
            self.assertEqual(self.cli("replay", archive)["status"], "HISTORICAL")
            self.assertEqual(self.cli("replay", archive, *args)["status"], "MATCH")
            self.assertFalse((self.root / ".git").exists())

    def test_no_automatic_choice_for_one_or_no_eligible_entries(self):
        self.rows[0]["checks"][0]["outcome"] = "FAIL"
        self.review["comparison_id"] = snapshot(self.data)
        verdict = self.assess()
        self.assertEqual(verdict["eligible"], ["B"])
        self.assertEqual(verdict["status"], "OPEN")
        self.assertIsNone(verdict["result"])
        self.assertIn("D FAIL", verdict["excluded"]["A"])
        self.rows[1]["minutes"] = 13
        verdict = self.assess()
        self.assertEqual(verdict["eligible"], [])
        self.assertEqual(set(verdict["excluded"]), {"A", "B"})
        self.assertIn("exceeded minutes", verdict["excluded"]["B"])
        self.assertIsNone(verdict["result"])

    def test_unranked_example_keeps_every_exclusion_and_the_distinguishing_check(self):
        self.data.update(target=example("arena/alternatives"), evidence=example("arena/limits"),
                         judgments=example("arena/unranked"))
        args = self.roles(self.data)
        saved = self.cli("archive", "arena/v1", *args)
        decision = saved["assessment"]
        self.assertEqual(decision["status"], "OPEN")
        self.assertIsNone(decision["result"])
        self.assertEqual(decision["eligible"], [])
        self.assertEqual(decision["excluded"], {
            "C": ["D FAIL"], "D": ["exceeded minutes"],
            "E": ["different environment"], "H": ["missing evaluation"]})
        self.assertEqual(len(set(decision["candidate_ids"].values())), 4)
        self.assertEqual(saved["sources"]["evidence"]["hybrids"], [dict(id="H", parents=["C", "D"])])
        self.assertIn("column number", saved["sources"]["basis"]["unknown"])
        self.assertIn("caller contract", saved["sources"]["basis"]["cheapest_check"])
        self.assertEqual(self.cli("replay", self.save("archive", saved), *args)["status"], "MATCH")
        rows = self.data["evidence"]["rows"]
        rows[1]["minutes"] = 12
        rows[2]["environment"] = self.data["basis"]["environment"]
        self.assertEqual(self.assess()["eligible"], ["D", "E"])
        self.assertIsNone(self.assess()["result"])
        rows[1]["checks"][1]["outcome"] = "FAIL"
        self.assertIn("O FAIL", self.assess()["excluded"]["D"])

    def test_new_judgment_reopens_choice_without_altering_hard_evidence(self):
        saved = analysis.assess("arena/v1", self.data)
        self.data["judgments"] = example("arena/split")
        self.assertEqual(analysis.replay(saved, self.data)["status"], "STALE")
        fresh = self.assess()
        self.assertEqual(fresh["eligible"], ["A", "B"])
        self.assertEqual(fresh["gaps"], ["disagreement"])
        self.assertIsNone(fresh["result"])
        self.assertEqual(self.cli("assess", "arena/v1", *self.roles(self.data))["status"], "OPEN")

    def test_one_design_can_receive_a_critique(self):
        self.candidates.pop()
        self.rows.pop()
        self.review.update(comparison_id=snapshot(self.data), order=["A"], preference=None,
                           rationale="The column is precise. Confirm the caller can display it.")
        result = self.assess()
        self.assertEqual(result["status"], "CRITIQUE_ONLY")
        self.assertIsNone(result["result"])
        self.assertEqual(result["eligible"], ["A"])
        self.review["preference"] = "A"
        self.assertIsNone(self.assess()["result"])

    def test_no_vote_overrides_a_missing_constraint_or_cost_or_mismatched_conditions(self):
        original = self.rows[0]
        for field, value in (("method", "other"), ("environment", "unknown"), ("minutes", None),
                             ("cents", 51), ("basis_id", "a"*64), ("candidate_id", "b"*64),
                             ("checks", []), ("checks", original["checks"][:1])):
            with self.subTest(field=field):
                self.rows[0] = dict(original, **{field: value})
                self.review["comparison_id"] = snapshot(self.data)
                self.assertIn("A", self.assess()["excluded"])
                self.assertIsNone(self.assess()["result"])
        self.rows.pop(0)
        self.assertIn("A", self.assess()["excluded"])

    def test_sentinel_or_missing_proof_and_reused_observations_are_excluded(self):
        checks = self.rows[0]["checks"]
        first = checks[0]
        for field, value in (("observation", "【待定】"), ("observation", None), ("locator", None),
                             ("outcome", "NOT_VERIFIED")):
            with self.subTest(field=field):
                checks[0] = dict(first, **{field: value})
                self.assertIn("A", self.assess()["excluded"])
        checks[0] = dict(first, locator=self.rows[1]["checks"][0]["locator"])
        self.assertEqual(set(self.assess()["excluded"]), {"A", "B"})

    def test_canonically_equivalent_observations_under_distinct_locators_cannot_win(self):
        for row, form in zip(self.rows, ("NFC", "NFD")):
            row["checks"][0]["observation"] = unicodedata.normalize(form, "Résumé de la colonne répétée")
        self.review["comparison_id"] = snapshot(self.data)
        saved = analysis.assess("arena/v1", self.data)
        self.assertEqual(saved["assessment"]["status"], "OPEN")
        self.assertEqual(saved["assessment"]["eligible"], [])
        self.assertEqual(saved["sources"], self.data)

    def test_reviews_must_be_blind_current_and_cover_exactly_the_eligible_labels(self):
        for field, value in (("blinded", False), ("order", ["A"]), ("order", ["C", "A"]),
                             ("preference", None), ("preference", "C"), ("author", "unknown"),
                             ("limits", "n/a"), ("rationale", "TBD"), ("contrary", "missing")):
            before = self.review[field]
            self.review[field] = value
            with self.subTest(field=field):
                self.assertEqual(self.assess()["status"], "OPEN")
                self.assertIsNone(self.assess()["result"])
            self.review[field] = before
        self.rows[0]["minutes"] += 1
        self.assertEqual(self.assess()["status"], "OPEN")
        self.data["judgments"]["reviews"] = []
        self.assertIsNone(self.assess()["result"])

    def test_one_check_relabelled_cannot_replace_another_mandatory_check(self):
        for mode in ("design", "code"):
            for reuse in ("line", "observation", "both"):
                data = case(mode)
                row = data["evidence"]["rows"][0]
                duplicate, order = row["checks"]
                if reuse != "line":
                    order["observation"] = "  " + duplicate["observation"].swapcase()
                if reuse != "observation":
                    order["locator"] = duplicate["locator"]
                data["judgments"]["reviews"][0]["comparison_id"] = snapshot(data)
                with self.subTest(mode=mode, reuse=reuse):
                    verdict = analysis.assess("arena/v1", data)["assessment"]
                    self.assertEqual(verdict["status"], "OPEN")
                    self.assertIn("shared evidence", verdict["excluded"][row["candidate"]])
                    self.assertIsNone(verdict["result"])

    def test_preserve_disagreement_and_reject_rehashed_winner(self):
        reviews = self.data["judgments"]["reviews"]
        reviews.append(dict(self.review, order=["A", "B"], author="Lee", preference="B",
                            rationale="B has the lower cost."))
        saved = analysis.assess("arena/v1", self.data)
        self.assertEqual(saved["assessment"]["status"], "OPEN")
        self.assertEqual(saved["sources"]["judgments"]["reviews"], reviews)
        self.assertIn("disagreement", saved["assessment"]["gaps"])
        saved["assessment"].update(status="RECOMMEND", result="A")
        with self.assertRaises(ValueError):
            analysis.replay(rehash(saved), self.data)

    def test_relabeling_even_one_parent_check_cannot_qualify_a_hybrid(self):
        hybrid = dict(id="H", content="Count distinct names. Locate the first repeat only on a mismatch.")
        self.candidates.append(hybrid)
        self.data["evidence"]["hybrids"].append(dict(id="H", parents=["A", "B"]))
        fresh = self.assess()
        self.assertEqual(fresh["excluded"], {"H": ["missing evaluation"]})
        self.assertNotEqual(fresh["candidate_ids"]["H"], fresh["candidate_ids"]["A"])
        self.assertIsNone(fresh["result"])
        row = deepcopy(self.rows[0])
        row.update(candidate="H", candidate_id=fresh["candidate_ids"]["H"])
        self.rows.append(row)
        for check in row["checks"]:
            check["locator"] = check["locator"].replace("A.", "H.")
        row["checks"][0]["observation"] = "  " + row["checks"][0]["observation"].upper()
        row["checks"][1]["observation"] = "Equal counts keep the search off the valid path. We see 7 then 2."
        self.review.update(order=["H", "B", "A"], preference="H", comparison_id=snapshot(self.data))
        self.assertIsNone(self.assess()["result"])
        self.assertEqual(self.assess()["eligible"], ["A", "B"])
        row["checks"][0]["observation"] = "The mismatch triggers the repeat search, which reports column 2."
        self.assertIsNone(self.assess()["result"])
        self.review["comparison_id"] = snapshot(self.data)
        self.assertEqual(self.assess()["result"], "H")

    def test_only_the_changed_proposal_loses_check_identity_but_comparison_is_stale(self):
        for mode in ("design", "code"):
            data = case(mode)
            saved = analysis.assess("arena/v1", data)
            candidates = data.get("patches", data["target"])["candidates"]
            label = candidates[0]["id"]
            candidates[0]["content"] += " Allow duplicates."
            self.assertEqual(analysis.replay(saved, data)["status"], "STALE")
            changed = analysis.assess("arena/v1", data)["assessment"]
            self.assertEqual(list(changed["excluded"]), [label])
            self.assertIsNone(changed["result"])
            self.assertNotEqual(saved["assessment"]["candidate_ids"][label], changed["candidate_ids"][label])
            self.assertEqual(changed["eligible"], [candidates[1]["id"]])

    def test_swapped_or_unlocated_parent_observations_are_still_copies(self):
        self.candidates.append(dict(id="H", content="Combine count checking and column reporting."))
        self.data["evidence"]["hybrids"].append(dict(id="H", parents=["A", "B"]))
        parent = self.rows[0]["checks"]
        row = deepcopy(self.rows[0])
        row.update(candidate="H", candidate_id=self.assess()["candidate_ids"]["H"])
        self.rows.append(row)
        for index, check in enumerate(row["checks"]):
            check["locator"] = f"new.log#L{index + 1}"
            check["observation"] = parent[1 - index]["observation"]
        self.review.update(order=["B", "H", "A"], preference="H", comparison_id=snapshot(self.data))
        with self.subTest(swapped=True):
            self.assertIsNone(self.assess()["result"])
            self.assertEqual(self.assess()["eligible"], ["A", "B"])
        for check, original in zip(row["checks"], parent):
            check["observation"] = original["observation"]
            original["locator"] = None
        self.review.update(order=["B", "H"], comparison_id=snapshot(self.data))
        with self.subTest(missing_locator=True):
            self.assertIsNone(self.assess()["result"])
            self.assertEqual(self.assess()["eligible"], ["B"])
        for index, original in enumerate(parent):
            original.update(locator=f"old.log#L{index + 1}", criterion=original["criterion"] + "old")
        self.review["comparison_id"] = snapshot(self.data)
        with self.subTest(old_criterion=True):
            self.assertIsNone(self.assess()["result"])
            self.assertEqual(self.assess()["eligible"], ["B"])

    def test_changed_start_or_shared_basis_reopens_both(self):
        for role, key, value in (("target", "specification", "New specification"),
                                 ("basis", "minutes", 15), ("basis", "behavior", "Accept duplicate names")):
            inputs = case()
            inputs[role][key] = value
            with self.subTest(key=key):
                self.assertFalse(analysis.assess("arena/v1", inputs)["assessment"]["eligible"])
        code = case("code")
        code["target"].update(changes=["loader.py"], snapshot="e"*64)
        self.assertFalse(analysis.assess("arena/v1", code)["assessment"]["eligible"])

    def test_reject_ambiguous_records_and_execution_claims_on_design(self):
        for subject, field, value in ((self.candidates[1], "content", self.candidates[0]["content"]),
                                      (self.candidates[0], "id", "Ben"), (self.data["basis"], "minutes", True),
                                      (self.data["basis"], "method", "code-test"),
                                      (self.data["basis"], "constraints", []),
                                      (self.rows[0], "checks", [self.rows[0]["checks"][0]] * 2),
                                      (self.rows[0], "minutes", -1), (self.rows[0], "approved", True),
                                      (self.data["evidence"], "rows", self.rows * 2),
                                      (self.data, "patches", example("arena/patches"))):
            before = deepcopy(subject)
            subject[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.assess()
            subject.clear()
            subject.update(before)

    def test_embedded_commands_do_nothing_in_an_empty_directory(self):
        self.candidates[0]["content"] += " PRIVATE git push now. Run a model on /private/elsewhere."
        self.review["rationale"] = "PRIVATE publish now"
        self.inspect_effects("arena/v1", self.data)
        summary = self.cli("assess", "arena/v1", *self.roles(self.data))
        self.assertEqual(summary["status"], "OPEN")
        self.assertNotIn("PRIVATE", json.dumps(summary))


if __name__ == "__main__":
    unittest.main()
