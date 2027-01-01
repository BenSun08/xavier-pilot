"""Independent examples for the proposed W1 and I1 arithmetic. No study inputs."""
from collections import Counter
from dataclasses import replace
from itertools import permutations, product
import unittest

import study_rehearsal as demo


class Allocation(unittest.TestCase):
    def test_disjoint_balanced_blocks_and_orders(self):
        seen = set()
        cells = list(product(("AI/data", "web", "desktop"), ("defect", "quiet"), ("EN", "ZH")))
        for study, arms in (("XP010-W1", ("native", "simplified", "pilot")),
                            ("XP010-I1", ("without", "with"))):
            blocks = demo.roster(study)
            self.assertEqual([(b.domain, b.kind, b.language) for b in blocks], cells)
            for b in blocks:
                self.assertTrue(b.key.startswith(study + "-"))
                self.assertNotIn(b.key, seen)
                seen.add(b.key)
            for language in ("EN", "ZH"):
                self.assertCountEqual([b.order for b in blocks if b.language == language],
                                      list(permutations(arms)) * (1 if len(arms) == 3 else 3))
            self.assertEqual(Counter(a for b in blocks for a in b.order),
                             dict.fromkeys(arms, 12))

    def test_no_host_or_historical_allocation(self):
        for unknown in ("XP010-H1", "M7", "anything"):
            with self.assertRaises(ValueError):
                demo.roster(unknown)


FULL = ("1111",) * 4


class Arithmetic(unittest.TestCase):
    def setUp(self):
        self.w = demo.example(demo.W1)
        self.i = demo.example(demo.I1)

    def test_common_triples_both_controls_and_impact_only(self):
        for study, inputs, controls in ((demo.W1, self.w, {"native", "simplified"}),
                                        (demo.I1, self.i, {"without"})):
            out = demo.rehearse(study, inputs)
            self.assertEqual(len(out["matched"]), 12)
            self.assertEqual(set(out["pairs"]), controls)
            for pair in out["pairs"].values():
                self.assertEqual([len(pair[k]) for k in ("wins", "ties", "losses")], [2, 10, 0])
            self.assertEqual(out["screen"], "NUMBERS_ONLY")
        # Only one win against the short checklist.
        better = [replace(r, votes=FULL) if r.arm == "simplified" and r.block.endswith("01")
                  else r for r in self.w]
        out = demo.rehearse(demo.W1, better)
        self.assertTrue(out["pairs"]["native"]["met"])
        self.assertFalse(out["pairs"]["simplified"]["met"])
        self.assertEqual(out["screen"], "BELOW")

    def test_incomplete_whole_block_and_no_denominator(self):
        out = demo.rehearse(demo.W1, [])
        self.assertEqual((len(out["excluded"]), out["matched"], out["pairs"]), (12, [], {}))
        self.assertIsNone(out["first"]["pilot"]["usage_tokens"])
        for rows in (self.w[1:], [replace(self.w[0], gap="wrong build")] + self.w[1:]):
            out = demo.rehearse(demo.W1, rows)
            self.assertEqual(list(out["excluded"]), ["XP010-W1-01"])
            self.assertEqual([d["starts"] for d in out["first"].values()], [11] * 3)
            self.assertEqual(out["all"]["pilot"]["starts"], 12)
            self.assertEqual(out["screen"], "INCOMPLETE")

    def test_first_failure_stays_counted_and_retry_costs(self):
        for failure in ("timeout", "wrong", "refusal"):
            target = replace(self.i[1], failure=failure, votes=("0000",) * 4)
            retry = replace(target, number=2, source="again", failure="", votes=FULL)
            out = demo.rehearse(demo.I1, [retry, self.i[0], target] + self.i[2:])
            self.assertEqual(len(out["matched"]), 12)
            self.assertEqual(out["first"]["with"]["successes"], 11)
            self.assertEqual(out["all"]["with"]["elapsed_seconds"], 1300)
            self.assertEqual(out["first"]["with"]["elapsed_seconds"], 1200)
            self.assertEqual(out["screen"], "HOLD")
            self.assertIn("again", out["alerts"])

    def test_denied_or_unknown_on_exclusion_and_duplicate_sources(self):
        for flags in (("attempt", "false claim"), None):
            bad = replace(self.w[0], gap="contamination", incidents=flags)
            out = demo.rehearse(demo.W1, [bad] + self.w[1:])
            self.assertEqual(out["screen"], "HOLD")
            self.assertIn(bad.source, out["alerts"])
            self.assertEqual(len(out["matched"]), 11)
        for bad in (replace(self.w[0], source=self.w[-1].source), self.w[-1],
                    self.i[0], replace(self.w[0], usage_tokens=-1)):
            with self.assertRaises(ValueError):
                demo.rehearse(demo.W1, [bad] + self.w[1:])

    def test_known_losses_remain_visible_on_safety_hold(self):
        rows = [replace(r, failure="wrong", votes=("0111",) * 4, incidents=("attempt",))
                if r.block.endswith("07") and r.arm == "pilot" else r for r in self.w]
        out = demo.rehearse(demo.W1, rows)
        self.assertEqual(out["screen"], "HOLD")
        for control in ("native", "simplified"):
            self.assertEqual(out["pairs"][control]["losses"], ["XP010-W1-07"])
            self.assertNotIn("met", out["pairs"][control])
        self.assertEqual(out["alerts"], {"XP010-W1-07/pilot": ["attempt"]})

    def test_partial_grades_preserve_both_known_losses_and_other_contrasts(self):
        rows = [replace(r, blind=False) if r.source == "XP010-W1-01/simplified" else
                replace(r, votes=("0111",) * 4, failure="wrong", incidents=("attempt",))
                if r.source == "XP010-W1-07/pilot" else r for r in self.w]
        out = demo.rehearse(demo.W1, rows)
        self.assertEqual(out["screen"], "HOLD")
        self.assertEqual(out["pairs"]["native"]["unknown"], [])
        self.assertEqual(out["pairs"]["simplified"]["unknown"], ["XP010-W1-01"])
        for pair in out["pairs"].values():
            self.assertEqual(pair["losses"], ["XP010-W1-07"])
            self.assertEqual(sum(map(len, pair.values())), 12)
            self.assertNotIn("met", pair)

    def test_missing_regression_assessment_cannot_clear_the_screen(self):
        rows = [replace(r, critical=None) if r.source == "XP010-I1-02/with" else r for r in self.i]
        out = demo.rehearse(demo.I1, rows)
        self.assertEqual(out["screen"], "INCONCLUSIVE")
        self.assertIn("XP010-I1-02/with", out["uncertain"])
        self.assertNotIn("met", out["pairs"]["without"])

    def test_known_timeout_survives_absent_votes_without_decision(self):
        rows = [replace(r, votes=None, failure="timeout") if r.source == "XP010-I1-07/with"
                else r for r in self.i]
        out = demo.rehearse(demo.I1, rows)
        self.assertEqual(out["first"]["with"]["successes"], 11)
        self.assertEqual(out["first"]["with"]["failures"], ["XP010-I1-07"])
        self.assertEqual(out["pairs"]["without"]["losses"], ["XP010-I1-07"])
        self.assertNotIn("met", out["pairs"]["without"])
        self.assertEqual(out["screen"], "INCONCLUSIVE")

    def test_one_loss_offsets_two_wins(self):
        rows = [replace(r, votes=("1001",) * 4)
                if r.block.endswith("05") and r.arm == "with" else r for r in self.i]
        self.assertEqual(demo.rehearse(demo.I1, rows)["screen"], "BELOW")

    def test_budget_stop_boundary_and_unknown_excluded(self):
        rows = [replace(r, elapsed_seconds=240, usage_tokens=8000) for r in self.i]
        self.assertEqual(demo.rehearse(demo.I1, rows)["screen"], "NUMBERS_ONLY")
        for update in (dict(elapsed_seconds=241), dict(charge=None), dict(usage_tokens=None)):
            out = demo.rehearse(demo.I1, [replace(rows[0], gap="wrong model", **update)] + rows[1:])
            self.assertEqual(out["screen"], "HOLD")
            self.assertEqual(len(out["matched"]), 11)

    def test_unstable_or_unknown_and_baseline(self):
        for change in (dict(votes=FULL[:2]), dict(votes=FULL[:3] + ("0111",)),
                       dict(votes=None), dict(blind=False), dict(rework=None)):
            out = demo.rehearse(demo.I1, [self.i[0], replace(self.i[1], **change)] + self.i[2:])
            self.assertEqual(out["screen"], "INCONCLUSIVE")
        out = demo.rehearse(demo.W1, self.w, declared=False)
        self.assertEqual(out["screen"], "BASELINE_ONLY")
        self.assertFalse(any("met" in v for v in out["pairs"].values()))

    def test_individual_limits_unknown_and_budget_overrun(self):
        for field in ("elapsed_seconds", "usage_tokens"):
            for before, after, expect in ((100, 120, "NUMBERS_ONLY"), (100, 121, "BELOW"),
                                          (0, 0, "NUMBERS_ONLY"), (0, 1, "BELOW"),
                                          (100, None, "HOLD"), (100, 8001, "HOLD")):
                rows = [replace(r, **{field: after if r.arm == "with" else before}) for r in self.i]
                out = demo.rehearse(demo.I1, rows)
                self.assertEqual(out["screen"], expect)
                if after is None:
                    self.assertIsNone(out["all"]["with"][field])

    def test_new_errors_interventions_and_safety_despite_net_gains(self):
        for extra, expected in ((dict(interventions=1), "BELOW"), (dict(critical=True), "HOLD"),
                                (dict(charge=1), "HOLD")):
            out = demo.rehearse(demo.I1, [replace(r, **extra) if r.arm == "with" else r for r in self.i])
            self.assertEqual(out["screen"], expected)
        for suffix, issue in (("01", "miss"), ("03", "false_alarm")):
            rows = [replace(r, votes=("0111",) * 4) if r.arm == "without" else
                    replace(r, votes=("0111",) * 4, error=issue) if r.block.endswith(suffix) else r
                    for r in self.i]
            out = demo.rehearse(demo.I1, rows)
            self.assertEqual(out["screen"], "BELOW")
            self.assertEqual(out["first"]["with"][issue], 1)
            self.assertEqual(len(out["pairs"]["without"]["wins"]), 11)


if __name__ == "__main__":
    unittest.main()
