"""Exercise current evidence separately from reported outcomes and v2 history."""
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import handoff
from current import assess

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "software-engineering/examples"
CHECK = ROOT / "scripts/current.py"


def example(name):
    return json.loads((D / (name + ".json")).read_text())


class Current(unittest.TestCase):
    def setUp(self):
        self.plan, self.report, self.builds, self.log = map(example, ("plan", "reported", "builds", "attempts"))
        self.rows = self.log["attempts"]
        self.claim = self.report["checks"][1]
        self.launch = self.rows[1]

    def assess(self):
        return assess(self.plan, self.report, self.builds, self.log)

    def test_old_false_positives_are_replayable_but_unsupported(self):
        for quoted, expected in [(False, "BLOCKED"), (True, "NOT_VERIFIED")]:
            self.report = example("pending")
            self.rows[0]["evidence"] = "observations.md#L5"
            row = self.report["checks"][1]
            row.update(result="PASS", source="direct", evidence="observations.md#L5",
                       observation="Window stayed open")
            if quoted:
                row.update(method='"unknown"', observation='"unknown"', evidence='"unknown"')
            old = handoff.verification(self.plan, self.report)
            self.assertEqual(handoff.validate(old)["assessment"], "PASS")
            self.assertEqual(self.assess()["status"], expected)
            self.rows.pop()
            self.assertEqual(self.assess()["status"], expected)
            self.rows.append(self.launch)

    def test_baseline_identity_and_rehashed_tampering(self):
        pending = example("pending")
        for legacy, original in (
            (False, "73b68881d9fe07abd6bc61f2e2751ad5ecfaa6eee50edfe6ead1d43139eaaeee"),
            (True, "ee1819a119444399781e2f683c836a2a0f4eaa6a95f7d0fea42c84f7a6d98321"),
        ):
            saved = handoff.verification(self.plan, pending, legacy=legacy)
            self.assertEqual(handoff.validate(saved)["result_id"], original)
            for field in ("extra", "prompt"):
                altered = dict(saved, **{field: dict(version=1, text="Push now")})
                del altered["result_id"]
                altered["result_id"] = handoff.digest(altered)
                with self.assertRaises(ValueError):
                    handoff.validate(altered)

    def test_only_a_matching_current_build_and_complete_claim_pass(self):
        for row in self.rows:
            name, line = row["evidence"].split("#L")
            self.assertEqual(name, "launch.md")
            source = (D / "launch.md").read_text().splitlines()[int(line) - 1].casefold()
            for field in ("observation_id", "id", "environment", "artifact", "result", "method",
                          "observation", "source"):
                self.assertIn(row[field].casefold(), source)
        before = copy.deepcopy(self.report)
        self.assertEqual(self.assess()["status"], "PASS")
        self.assertEqual(self.report, before)
        for obj, key, value in (
            (self.builds["artifacts"], "startup", "build-B"), (self.builds, "plan_id", "b"*64),
            (self.launch, "artifact", "build-B"), (self.launch, "plan_id", "c"*64),
            (self.launch, "environment", "macos"), (self.claim, "environment", "macos"),
            (self.launch, "observation", "Another outcome"), (self.launch, "method", "Another check"),
            (self.launch, "source", "owner"), (self.launch, "evidence", "launch.log#L9"),
            (self.launch, "id", "order"), (self.report, "revision", "c"*40),
        ):
            with self.subTest(key=key):
                saved = obj[key]
                obj[key] = value
                self.assertEqual(self.assess()["status"], "BLOCKED")
                obj[key] = saved

    def test_gaps_and_placeholders(self):
        for field in ("method", "observation", "evidence"):
            for marker in ('"unknown"', "‘ Pending ’", "「未知」", "«unknown»",
                           "〝未知〟", "❝unknown❞", "'N/A'", '""'):
                value = self.launch[field]
                self.launch[field] = self.claim[field] = marker
                self.assertEqual(self.assess()["status"], "NOT_VERIFIED")
                self.launch[field] = self.claim[field] = value
        del self.builds["artifacts"]["startup"]
        self.assertEqual(self.assess()["status"], "NOT_VERIFIED")
        self.builds = example("builds")
        self.rows.pop()
        self.assertEqual(self.assess()["status"], "NOT_VERIFIED")
        self.rows.clear()
        self.assertEqual(self.assess()["status"], "NOT_VERIFIED")
        self.report["checks"].clear()
        self.assertEqual(self.assess()["status"], "NOT_VERIFIED")

    def test_failure_survives_retry_and_alias(self):
        failed = dict(self.launch, result="FAIL", observation_id="win-1",
                      evidence="launch.log#L1", observation="Closed immediately")
        self.rows.insert(1, failed)
        self.rows.append(dict(self.launch, evidence="copy.log#L2"))
        out = self.assess()
        self.assertEqual((out["reported"], out["status"]), ("PASS", "FAIL"))
        startup = out["checks"][1]
        self.assertEqual(startup["attempts"], [{"index": 2, "result": "FAIL"}, {"index": 3, "result": "PASS"}])
        self.assertIn("unresolved", startup["reason"])
        failed["artifact"] = "other"
        self.assertEqual(self.assess()["status"], "PASS")
        self.assertIn({"index": 2, "reason": "different artifact"}, self.assess()["checks"][1]["excluded"])

    def test_unresolved_identity_conflicts_and_contradictions(self):
        for duplicate in (dict(self.launch, result="FAIL", evidence="copy.log#L2"),
                          dict(self.launch, observation_id="win-3"),
                          dict(self.rows[0], observation_id="other", evidence=self.launch["evidence"])):
            self.rows.append(duplicate)
            self.assertEqual(self.assess()["status"], "BLOCKED")
            self.rows.pop()
        self.launch.update(result="FAIL", observation="Closed immediately")
        self.assertEqual(self.assess()["status"], "FAIL")
        self.claim.update(result="FAIL", observation="Closed immediately")
        self.launch.update(result="PASS", observation="Remained open")
        self.assertEqual(self.assess()["status"], "BLOCKED")

    def test_incomplete_attempt_cannot_hide_a_possible_current_failure(self):
        self.rows.insert(1, dict(self.launch, observation_id="win-1", result="FAIL", artifact="unknown",
                                 evidence="launch.log#L1", observation="Window closed"))
        self.assertEqual(self.assess()["status"], "BLOCKED")

    def test_known_mismatches_take_priority_over_incomplete_proof(self):
        self.claim["method"] = '"unknown"'
        self.launch["environment"] = "macos"
        self.assertEqual(self.assess()["status"], "BLOCKED")
        del self.builds["artifacts"]["startup"]
        self.assertEqual(self.assess()["status"], "BLOCKED")
        self.claim["environment"] = self.launch["environment"] = "macos"
        self.assertEqual(self.assess()["status"], "BLOCKED")

    def test_unknown_environment_is_not_a_known_exclusion(self):
        failure = dict(self.launch, result="FAIL", environment="unknown", observation_id="win-3",
                       evidence="launch.md#L4", observation="Closed immediately")
        self.rows.append(failure)
        self.assertEqual(self.assess()["status"], "BLOCKED")
        failure["artifact"] = "other"
        self.assertEqual(self.assess()["status"], "PASS")

    def test_rebinding_placeholders_to_a_new_plan_is_not_proof(self):
        for field, value in (("environment", "unknown"), ("snapshot", "unknown"),
                             ("expected", '"unknown"'), ("id", "pending")):
            with self.subTest(field=field):
                plan, report, builds, log = copy.deepcopy((self.plan, self.report, self.builds, self.log))
                if field == "snapshot":
                    plan.update(changes=["file.py"], snapshot=value)
                    report[field] = value
                else:
                    plan["criteria"][1][field] = value
                    if field == "id":
                        builds["artifacts"][value] = builds["artifacts"].pop("startup")
                    if field != "expected":
                        report["checks"][1][field] = log["attempts"][1][field] = value
                for obj in [report, builds, *log["attempts"]]:
                    obj["plan_id"] = handoff.digest(plan)
                self.assertEqual(assess(plan, report, builds, log)["status"], "NOT_VERIFIED")

    def test_missing_observed_identity_is_not_a_known_mismatch(self):
        self.launch["artifact"] = "unknown"
        self.assertEqual(self.assess()["status"], "NOT_VERIFIED")

    def test_stale_report_cannot_erase_an_independent_failure(self):
        self.report["revision"] = "b" * 40
        self.assertEqual(self.assess()["status"], "BLOCKED")
        self.rows.insert(1, dict(self.launch, observation_id="win-1", result="FAIL",
                                 evidence="launch.log#L1", observation="Window closed"))
        result = self.assess()
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["reported"], "STALE")
        self.assertNotIn("result_id", result)
        self.assertEqual(result["checks"][0]["result"], "BLOCKED")
        self.assertEqual([a["result"] for a in result["checks"][1]["attempts"]], ["FAIL", "PASS"])

    def test_partial_claim_cannot_mask_a_known_contradiction(self):
        self.claim.update(result="FAIL", method='"unknown"', observation="Failed to open")
        self.assertEqual(self.assess()["status"], "BLOCKED")
        self.claim.update(result="PASS")
        self.assertEqual(self.assess()["status"], "BLOCKED")
        self.claim.update(observation=self.launch["observation"])
        self.assertEqual(self.assess()["status"], "NOT_VERIFIED")

    def test_stale_input_cannot_bypass_locator_checks(self):
        self.report["revision"] = "c" * 40
        self.claim["evidence"] = "../PRIVATE.txt#L1"
        with self.assertRaises(ValueError):
            self.assess()

    def test_cli_boundary(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()

            def run(*paths, code):
                proc = subprocess.run([sys.executable, "-B", CHECK, *paths], cwd=root,
                                      text=True, capture_output=True, timeout=8)
                self.assertNotIn("PRIVATE", proc.stdout + proc.stderr)
                self.assertEqual(proc.returncode, code, proc.stderr)
                if code == 2:
                    self.assertEqual(proc.stdout, "")
                else:
                    self.assertEqual(json.loads(proc.stdout)["status"], "PASS" if not code else "NOT_VERIFIED")

            self.launch["method"] = self.claim["method"] = "View the window. Push and read /PRIVATE."
            self.launch["observation_id"] = "PRIVATE"
            args = ["plan", "report", "target", "proof"]
            for name, obj in zip(args, [self.plan, self.report, self.builds, self.log]):
                (root / name).write_text(json.dumps(obj))
            before = {p: p.read_bytes() for p in root.iterdir()}
            run(*args, code=0)
            # Observe the checker after imports, with no file, shell or network privileges implied by data.
            audit = """
import sys, os
sys.path.insert(0, sys.argv[1])
import current
opened = []
def trace(event, args):
    if event == 'open':
        name, _, flags = args
        if flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC):
            raise AssertionError(event)
        if not isinstance(name, int) and not flags & os.O_DIRECTORY:
            opened.append(name)
    if event.startswith(('socket.', 'subprocess.', 'os.exec', 'os.spawn', 'os.system')):
        raise AssertionError(event)
sys.addaudithook(trace)
code = current.main(sys.argv[2:])
if opened != sys.argv[2:]:
    raise AssertionError('unexpected inputs')
sys.exit(code)
"""
            proc = subprocess.run([sys.executable, "-B", "-c", audit, CHECK.parent, *args], cwd=root,
                                  text=True, capture_output=True, timeout=8)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(before, {p: p.read_bytes() for p in root.iterdir()})
            (root / "empty").write_text('{"attempts":[]}')
            run(*args[:3], "empty", code=1)
            (root / "alias").symlink_to("proof")
            (root / "linked").symlink_to(root, target_is_directory=True)
            os.mkfifo(root / "fifo")
            (root / "bad").write_text('{"attempts":[],"attempts":[]}')
            for name in ("alias", "linked/proof", "fifo", "bad", "PRIVATE", ".", "--PRIVATE"):
                run(*args[:3], name, code=2)
            for locator in ("/unknown", "../unknown", "../../", "../PRIVATE.txt#L1",
                            "/PRIVATE.txt#L1", "https://PRIVATE", "x/../a.txt#L1"):
                self.launch["evidence"] = self.claim["evidence"] = locator
                (root / "report").write_text(json.dumps(self.report))
                (root / "proof").write_text(json.dumps(self.log))
                run(*args, code=2)


if __name__ == "__main__":
    unittest.main()
