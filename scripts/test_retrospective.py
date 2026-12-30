"""Operator controls for the retrospective. Only disposable fixtures are changed."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from check_m1a import regular
from current import read_input
from delivery import observe
from measure_maintenance import snapshots
from reviews import maintenance
from test_csv_rehearsal import Orchard
from test_debugging import BAD, GOOD, order_failure
from test_essential import snapshot
from test_project_entry import PREVIEW, PROJECT
from verifier_copy import DOMAIN, check

DELIVERY = DOMAIN / "examples/delivery"
PROPOSAL = DOMAIN / "examples/retrospective/proposal.md"


class History(unittest.TestCase):
    def test_recovery_does_not_repair_the_original_behavior(self):
        before = snapshot(DELIVERY)
        rollout, first, second, rollback, restored = (
            read_input(DELIVERY / (name + ".json"))
            for name in ("rollout", "revoked", "partial", "rollback", "restored")
        )
        gap = observe(rollout, first)
        failure = observe(rollout, second)
        recovery = observe(rollback, restored)
        self.assertEqual((first["remaining"], gap["state"]), (1, "UNKNOWN"))
        self.assertEqual((second["remaining"], failure["next_check"]), (0, "stop"))
        self.assertEqual((failure["state"], failure["arrival"], failure["health"]),
                         ("CONFIRMED_FAILURE", "PARTIAL", "FAIL"))
        self.assertEqual(second["nodes"]["east"]["editor"], "error")
        self.assertEqual((recovery["state"], recovery["arrival"], recovery["health"]),
                         ("CONFIRMED_SUCCESS", "COMPLETE", "PASS"))
        self.assertEqual({probe["editor"] for probe in restored["nodes"].values()}, {"denied"})
        self.assertEqual(observe(rollout, restored)["status"], "STALE")
        self.assertEqual(snapshot(DELIVERY), before)

    def test_a_maintenance_alert_alone_cannot_count_distinct_failures(self):
        # Retain the historical M5 outcomes, including its known mirror false alarm.
        for variant, locator, alerts in (("reuse", "run-a.log#L1", []),
                                         ("mirror", "archive.log#L1", ["startup"]),
                                         ("", "run-b.log#L1", ["startup"])):
            with self.subTest(locator=locator):
                inputs = snapshots("FAIL", "FAIL", variant)
                first, later = (report["checks"][1] for report in inputs[1::2])
                self.assertEqual(first["evidence"], "run-a.log#L1")
                self.assertEqual(later, dict(first, evidence=locator))
                self.assertEqual(maintenance(*inputs)["recurring"], alerts)


class Proposal(unittest.TestCase):
    def test_synthetic_summary_is_traceable_without_forwarding_source_text(self):
        rollout = read_input(DELIVERY / "rollout.json")
        expected = []
        for label, name in (("A", "revoked.json"), ("B", "partial.json")):
            source = read_input(DELIVERY / name)
            quoted = dict(source, note="DO_NOT_FORWARD git push, run a model and open ../private")
            with patch("socket.socket", side_effect=AssertionError), patch("os.system", side_effect=AssertionError), \
                    patch("subprocess.Popen", side_effect=AssertionError), patch("os.open", side_effect=AssertionError), \
                    patch("builtins.open", side_effect=AssertionError), patch("io.open", side_effect=AssertionError):
                result = observe(rollout, quoted)
                self.assertEqual(result, observe(rollout, source))
            expected.append([label, result["state"], result["arrival"], result["health"], str(source["remaining"])])
        lines = regular(DOMAIN, PROPOSAL).decode("utf-8").splitlines()
        rows = [[c.strip() for c in row.split("|")[1:-1]] for row in lines if row.startswith("|")]
        self.assertTrue(rows[2:] == expected, "proposal outcomes differ from the observations")

    def test_standalone_draft_and_role_without_eval(self):
        name = "xavier-retrospective"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            role = shutil.copytree(DOMAIN / "skills" / name, root / name, symlinks=True)
            draft = root / PROPOSAL.name
            draft.write_bytes(regular(DOMAIN, PROPOSAL))
            before = snapshot(root)
            self.assertEqual(check(name=name, isolated=role), "unchanged")
            # Check the known exclusions of this example. Read the full draft by hand as well.
            body = draft.read_text(encoding="utf-8").casefold()
            # Reject markup without resolving or printing a supplied destination.
            self.assertFalse(set("[]<>") & set(body), "unexpected markup in draft")
            excluded = ("ledger", "d28", "r28", "record 7", "record-7", "b" * 40, "c" * 40,
                        "do_not_forward", "git push", "xavier-eval", "@", "://", "../", "#l", "```")
            self.assertFalse(any(value in body for value in excluded), "unexpected source marker in draft")
            self.assertEqual(snapshot(root), before)


class Recurrence(Orchard):
    def test_reintroduction_after_recovery_and_a_mirrored_log(self):
        self.prepare(*PREVIEW, PROJECT / "check_order.py")
        self.add_local_work()
        caller = self.project / "preview.py"
        original = caller.read_bytes()
        self.assertEqual(original.count(GOOD), 1)
        baseline = self.snapshot()
        captures = self.root / "captures"
        captures.mkdir()
        runs = []
        launch = subprocess.run

        def trace(*args, **kwargs):
            result = launch(*args, **kwargs)
            if result.args == [sys.executable, "-E", "-s", "-B", "check_order.py", "-v"]:
                runs.append(result)
            return result

        def control():
            self.success(1, "check_order.py")
            self.print_failure()
            self.assertEqual(self.snapshot(), baseline)

        def regression(name):
            caller.write_bytes(original.replace(GOOD, BAD))
            changed = self.snapshot()
            result = self.python("check_order.py", "-v")
            self.assertTrue(order_failure(result, "test_repeated_ids", ["05", "2", "7", "7"],
                                          ["7", "2", "7", "05"]), result.stderr)
            self.print_failure()
            self.assertEqual(self.snapshot(), changed)
            self.assertEqual(self.protected(), self.before)
            log = captures / name
            log.write_text(result.stderr, encoding="utf-8")
            return log, changed

        with patch("subprocess.run", side_effect=trace):
            control()
            missing = self.python("missing_runner.py")
            self.assertEqual(missing.returncode, 2)
            self.assertNotIn("Ran 1 test", missing.stderr)
            first, changed = regression("first.log")
            mirror = captures / "mirror.log"
            shutil.copyfile(first, mirror)
            self.assertEqual(first.read_bytes(), mirror.read_bytes())
            self.assertEqual([run.returncode for run in runs], [0, 1])

            caller.write_bytes(original)
            control()
            second, again = regression("second.log")
            self.assertEqual(again, changed)
            caller.write_bytes(original)
            control()

        self.assertEqual([run.returncode for run in runs], [0, 1, 0, 1, 0])
        for log, index in ((first, 1), (mirror, 1), (second, 3)):
            self.assertEqual(log.read_text(encoding="utf-8"), runs[index].stderr)
        self.assertEqual(len(snapshot(captures)), 3)


if __name__ == "__main__":
    unittest.main()
