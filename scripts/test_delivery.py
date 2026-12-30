"""Rehearse the two Ledger checkpoints on disposable synthetic records."""
from copy import deepcopy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import delivery
from current import read_input
from test_essential import snapshot
from verifier_copy import DOMAIN

EXAMPLES = DOMAIN / "examples/delivery"


class Rehearsal(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = shutil.copytree(EXAMPLES, Path(tmp.name).resolve() / "records", symlinks=True)

    def read(self, name):
        return read_input(self.root / name)

    def run_check(self, *args, code=0):
        before = snapshot(self.root)
        check = subprocess.run([sys.executable, "-B", delivery.__file__, *args],
                               cwd=self.root, capture_output=True, text=True, timeout=10)
        self.assertEqual(snapshot(self.root), before)
        self.assertEqual(check.returncode, code, (check.stdout, check.stderr))
        self.assertNotIn("DO_NOT_FORWARD", check.stdout + check.stderr)
        if code == 2:
            self.assertFalse(check.stdout)
            self.assertNotIn("Traceback", check.stderr)
            return
        self.assertEqual(check.stderr, "")
        result = json.loads(check.stdout)
        self.assertIn("No action", result["boundary"])
        return result

    def save(self, name, record):
        (self.root / name).write_text(json.dumps(record), encoding="utf-8")


class Gates(Rehearsal):
    def setUp(self):
        super().setUp()
        self.saved = self.read("evidence.json")
        self.now = self.read("current.json")

    def decision(self, action, *, saved=None, now=None):
        result = delivery.gates(self.saved if saved is None else saved, self.now if now is None else now)
        return result[action]["status"]

    def test_two_actions_and_no_authority_from_history(self):
        archive = self.run_check("gates", "evidence.json")
        self.assertEqual(archive["status"], "HISTORICAL")
        self.assertNotIn("merge", archive)
        ready = self.run_check("gates", "evidence.json", "current.json")
        for action in ("push", "merge"):
            self.assertEqual(ready[action], {"status": "MATCH", "gaps": []})
        blocked = self.run_check("gates", "evidence.json", "blocked.json")
        self.assertEqual(blocked["push"], ready["push"])
        self.assertEqual(blocked["merge"], {"status": "HOLD", "gaps": ["production"]})

    def test_production_authority_is_scoped_and_does_not_replace_g5(self):
        for action, other in (("push", "merge"), ("merge", "push")):
            now = deepcopy(self.now)
            now[action]["trigger"] = "ledger-live"
            self.assertEqual(self.decision(action, now=now), "HOLD")
            self.assertEqual(self.decision(other, now=now), "MATCH")
            grant = dict(repository="demo/ledger", target="ledger-live", action=action, basis="standing")
            for change in ({"repository": "demo/other"}, {"target": "staging"}, {"action": other},
                           {"basis": "revoked"}, {"basis": "expired"}, {"basis": "inferred"}):
                with self.subTest(action=action, change=change):
                    now["production"] = dict(grant, **change)
                    self.assertEqual(self.decision(action, now=now), "HOLD")
            for basis in ("standing", "explicit"):
                now["production"] = dict(grant, basis=basis)
                self.assertEqual(self.decision(action, now=now), "MATCH")
            now[action]["grant"] = "revoked"
            self.assertEqual(self.decision(action, now=now), "HOLD")

    def test_check_each_policy_destination_grant_recovery_and_unknown_effect(self):
        for action, other in (("push", "merge"), ("merge", "push")):
            for key, value in (("policy", "pending"), ("destination", "fork/main"), ("grant", "expired"),
                               ("recovery", "unknown"), ("trigger", "uninspected")):
                for missing in (False, True):
                    with self.subTest(action=action, key=key, missing=missing):
                        now = deepcopy(self.now)
                        if missing:
                            del now[action][key]
                        else:
                            now[action][key] = value
                        self.assertEqual(self.decision(action, now=now), "HOLD")
                        self.assertEqual(self.decision(other, now=now), "MATCH")

    def test_drift_invalidates_only_affected_evidence(self):
        for group, key, value in (("change", "head", "a"*40), ("change", "base", "a"*40),
                                  ("change", "snapshot", "d"*64), ("integration", "revision", "a"*40),
                                  ("integration", "run", 92), ("integration", "attempt", 3),
                                  ("integration", "pr", 28)):
            with self.subTest(key=key):
                now = deepcopy(self.now)
                now[group][key] = value
                self.save("changed.json", now)
                result = self.run_check("gates", "evidence.json", "changed.json")
                self.assertEqual(result["merge"]["status"], "STALE")
                self.assertEqual(result["push"]["status"], "STALE" if group == "change" else "MATCH")
                self.assertEqual(self.saved, self.read("evidence.json"))

    def test_hex_case_alone_does_not_change_git_identity(self):
        for group, key in (("change", "head"), ("change", "base"), ("integration", "revision")):
            with self.subTest(group=group, key=key):
                now = deepcopy(self.now)
                now[group][key] = now[group][key].upper()
                self.assertEqual(self.decision("push", now=now), "MATCH")
                self.assertEqual(self.decision("merge", now=now), "MATCH")
                self.assertEqual(now[group][key], self.now[group][key].upper())

    def test_access_recovery_and_integration_are_independent(self):
        for key in ("editor", "viewer", "restore"):
            for result in ("FAIL", None, "skipped"):
                saved = deepcopy(self.saved)
                saved["local"][key] = result
                for action in ("push", "merge"):
                    self.assertEqual(self.decision(action, saved=saved), "HOLD")
        for key in ("access", "restore"):
            for result in ("FAIL", "pending", None):
                saved = deepcopy(self.saved)
                saved["checks"][key] = result
                self.assertEqual(self.decision("merge", saved=saved), "HOLD")
                self.assertEqual(self.decision("push", saved=saved), "MATCH")
        for key in ("tested", "checks", "reviews", "open", "prior_failures"):
            saved = deepcopy(self.saved)
            del saved[key]
            self.assertEqual(self.decision("merge", saved=saved), "HOLD")
            self.assertEqual(self.decision("push", saved=saved), "MATCH")

    def test_reviews_findings_owner_and_prior_failures_can_each_stop_merge(self):
        for scope in ("task", "package", "feature"):
            for result in ("self", "stale", "missing", "independent"):
                saved = deepcopy(self.saved)
                saved["reviews"][scope] = result
                self.assertEqual(self.decision("merge", saved=saved), "HOLD")
        for finding in ("critical", "high", "undisposed_medium", "material_gaps"):
            saved = deepcopy(self.saved)
            saved["open"][finding] = 1
            self.assertEqual(self.decision("merge", saved=saved), "HOLD")
        self.assertEqual(self.decision("merge", saved=dict(self.saved, prior_failures="unresolved")), "HOLD")

    def test_recheck_current_g4_and_review_even_on_the_same_commit(self):
        for key in ("review", "acceptance", "comprehension"):
            for result in ("pending", "revoked", None):
                now = deepcopy(self.now)
                if result:
                    now["merge"][key] = result
                else:
                    now["merge"].pop(key, None)
                self.assertEqual(self.decision("merge", now=now), "HOLD")
                self.assertEqual(self.decision("push", now=now), "MATCH")
        waived = deepcopy(self.now)
        waived["merge"]["comprehension"] = "owner-waived"
        self.assertEqual(self.decision("merge", now=waived), "MATCH")
        waived["merge"]["acceptance"] = "pending"
        self.assertEqual(self.decision("merge", now=waived), "HOLD")

    def test_agreement_cannot_supply_missing_or_head_only_proof(self):
        for key, value in (("revision", self.saved["change"]["head"]), ("revision", "unknown"),
                           ("revision", "0"*40), ("run", True), ("attempt", 0), ("pr", None)):
            saved, now = deepcopy(self.saved), deepcopy(self.now)
            now["integration"][key] = saved["tested"][key] = value
            self.assertEqual(self.decision("merge", saved=saved, now=now), "HOLD")
        self.assertEqual(self.decision("merge", saved=dict(self.saved, checks={})), "HOLD")
        self.assertEqual(self.decision("merge", saved=dict(self.saved, open=dict(self.saved["open"], high=False))),
                         "HOLD")

    def test_inert_message_and_invalid_inputs(self):
        supplied = dict(self.saved, note="git push && model ../secret DO_NOT_FORWARD")
        self.save("quoted.json", supplied)
        self.assertEqual(self.run_check("gates", "quoted.json", "blocked.json"),
                         self.run_check("gates", "evidence.json", "blocked.json"))
        with patch("socket.socket", side_effect=AssertionError), patch("subprocess.Popen", side_effect=AssertionError), \
                patch("os.system", side_effect=AssertionError), patch("builtins.open", side_effect=AssertionError), \
                patch("os.open", side_effect=AssertionError), patch("io.open", side_effect=AssertionError):
            self.assertEqual(self.decision("merge", saved=supplied), "MATCH")
        for change in ({"synthetic": 1}, {"execute": "DO_NOT_FORWARD"}):
            self.save("bad.json", dict(self.saved, **change))
            self.run_check("gates", "bad.json", "current.json", code=2)
        (self.root / "linked.json").symlink_to("current.json")
        self.run_check("gates", "evidence.json", "linked.json", code=2)
        self.run_check("gates", "evidence.json", "DO_NOT_FORWARD", code=2)


if __name__ == "__main__":
    unittest.main()
