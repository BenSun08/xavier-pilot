"""Open a synthetic analysis in a new process with explicit, independently named inputs."""
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import handoff
from evidence import digest
from test_essential import snapshot

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "software-engineering/examples"
CLI = ROOT / "scripts/analysis.py"


def example(name):
    return json.loads((D / (name + ".json")).read_text(encoding="utf-8"))


def launch():
    inputs = {role: example(name) for role, name in (
        ("plan", "plan"), ("report", "reported"), ("builds", "builds"), ("attempts", "attempts"))}
    plan = inputs["plan"]
    inputs.update(
        request=dict(kind="impact", synthetic=True, question="Check startup of A."),
        target=dict(type="code", repository=plan["repository"], revision=plan["revision"],
                    changes=[], snapshot=None),
        trace=dict(change="Change import", consumer="launcher", invariant="Packaged GUI opens",
                   counterexample="module not found", check="observe launch", criterion="startup",
                   environment="windows", artifact="build-A",
                   hypothesis=dict(author="Lin", effect="risk", claim="might miss an import",
                                   rationale="static discovery", contrary="source works",
                                   limits="no inventory")))
    return inputs


def rehash(result):
    result["analysis_id"] = digest({k: v for k, v in result.items() if k != "analysis_id"})
    return result


class Process(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()

    def save(self, name, data):
        (self.root / name).write_text(json.dumps(data), encoding="utf-8")
        return name

    def roles(self, inputs):
        return [key + "=" + self.save(key, value) for key, value in inputs.items()]

    def cli(self, *args, code=0):
        before = snapshot(self.root)
        proc = subprocess.run([sys.executable, "-B", CLI, *args], cwd=self.root,
                              text=True, capture_output=True, timeout=10)
        self.assertEqual(snapshot(self.root), before)
        self.assertEqual(proc.returncode, code, proc.stderr)
        self.assertNotIn("PRIVATE", proc.stderr)
        if code == 2:
            self.assertFalse(proc.stdout)
            self.assertNotIn("Traceback", proc.stderr)
            return
        self.assertFalse(proc.stderr)
        return json.loads(proc.stdout)

    def inspect_effects(self, rule, inputs):
        # Install the observer after interpreter imports, in a disposable process only.
        observer = """
import sys
sys.path.insert(0, sys.argv[1])
import analysis
def observe(event, args):
    if event == "open" and not isinstance(args[0], int):
        print(args[0], file=sys.stderr)
    if event.startswith(("socket.", "subprocess.", "os.exec", "os.spawn", "os.system")):
        raise AssertionError(event)
sys.addaudithook(observe)
sys.exit(analysis.main(sys.argv[2:]))
"""
        args = self.roles(inputs)
        before = snapshot(self.root)
        proc = subprocess.run([sys.executable, "-B", "-c", observer, CLI.parent, "assess", rule, *args],
                              cwd=self.root, text=True, capture_output=True, timeout=10)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertNotIn("PRIVATE", proc.stdout + proc.stderr)
        self.assertEqual([p for p in proc.stderr.splitlines() if p != "."], list(inputs))
        self.assertEqual(snapshot(self.root), before)


class Optional(Process):
    def test_replay_rebuilds_the_assessment_before_comparing_current_sources(self):
        inputs = launch()
        inputs["parent"] = handoff.verification(inputs["plan"], inputs["report"])
        args = self.roles(inputs)
        saved = self.cli("archive", "impact/v1", *args)
        self.assertEqual(saved["version"], "analysis/v1")
        self.assertEqual(saved["input_ids"], {k: digest(v) for k, v in inputs.items()})
        self.assertEqual(saved["analysis_id"], rehash(copy.deepcopy(saved))["analysis_id"])
        self.assertEqual(saved["assessment"]["checks"][1]["result"], "PASS")
        path = self.save("archive", saved)
        self.assertEqual(self.cli("replay", path)["status"], "HISTORICAL")
        self.assertEqual(self.cli("replay", path, *reversed(args))["status"], "MATCH")
        self.cli("replay", path, *args[:-1], code=2)
        inputs["attempts"]["attempts"].pop()
        self.assertEqual(self.cli("replay", path, *self.roles(inputs), code=1)["status"], "STALE")
        missing = self.cli("archive", "impact/v1", *args)
        self.assertEqual(missing["assessment"]["checks"][1]["result"], "NOT_VERIFIED")
        missing["assessment"] = saved["assessment"]
        self.cli("replay", self.save("forged", rehash(missing)), *args, code=2)

    def test_ordinary_output_and_replay_do_not_echo_source_text(self):
        inputs = launch()
        marker = "PRIVATE"
        shadow = self.root / marker
        shadow.write_text("do not open")
        inputs["trace"]["change"] = "push now and run model on " + str(shadow)
        args = self.roles(inputs)
        result = self.cli("assess", "impact/v1", *args)
        self.assertNotIn(marker, json.dumps(result))
        self.assertEqual(result["status"], "PASS")
        self.inspect_effects("impact/v1", inputs)
        saved = self.cli("archive", "impact/v1", *args)
        self.assertEqual(saved["analysis_id"], result["analysis_id"])
        self.assertNotIn(marker, json.dumps(self.cli("replay", self.save("archive", saved), *args)))

    def test_failed_observation_is_distinct_from_a_gap_and_from_other_failures(self):
        inputs = launch()
        for row in (inputs["report"]["checks"][0], inputs["attempts"]["attempts"][0]):
            row.update(result="FAIL", observation="Wrong order")
        result = self.cli("assess", "impact/v1", *self.roles(inputs))
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["focus"], "PASS")
        for row in (inputs["report"]["checks"][1], inputs["attempts"]["attempts"][1]):
            row.update(result="FAIL", observation="Window closed")
        result = self.cli("assess", "impact/v1", *self.roles(inputs))
        self.assertEqual(result["focus"], "FAIL")
        self.assertIn("observed failure", result["next_action"])

    def test_invalid_current_inputs_cannot_be_replayed_as_stale_or_archived(self):
        inputs = launch()
        path = self.save("archive", self.cli("archive", "impact/v1", *self.roles(inputs)))
        for role in ("report", "builds"):
            for value in ({"PRIVATE": True}, "short", None):
                with self.subTest(role=role, value=value):
                    changed = dict(inputs, **{role: dict(inputs[role], plan_id=value)})
                    args = self.roles(changed)
                    self.cli("archive", "impact/v1", *args, code=2)
                    self.cli("replay", path, *args, code=2)
            old = dict(inputs, **{role: dict(inputs[role], plan_id="b"*64)})
            args = self.roles(old)
            self.assertEqual(self.cli("assess", "impact/v1", *args)["status"], "BLOCKED")
            self.assertEqual(self.cli("replay", path, *args, code=1)["status"], "STALE")
        inputs["trace"]["extra"] = True
        self.cli("replay", path, *self.roles(inputs), code=2)

    def test_reject_bad_json_versions_roles_and_links_without_disclosure(self):
        args = self.roles(launch())
        cmd = ("assess", "impact/v1", *args)
        for extra in ("trace=PRIVATE", "PRIVATE=trace", "PRIVATE"):
            self.cli(*cmd, extra, code=2)
        self.cli("assess", "PRIVATE/v1", *args, code=2)
        self.cli("assess", "impact/v2", *args, code=2)
        self.cli("replay", "PRIVATE", code=2)
        target = self.root / "target"
        raw = target.read_bytes()
        for bad in (b'{"PRIVATE":1,"PRIVATE":2}', b'{"PRIVATE":1e999}', b'{"PRIVATE":NaN}',
                    b'{"PRIVATE":Infinity}', b'\xff', b" " * (2_000_001-len(raw)) + raw,
                    b'{"PRIVATE":1,' + raw[1:]):
            target.write_bytes(bad)
            self.cli(*cmd, code=2)
        target.write_bytes(b" " * (2_000_000-len(raw)) + raw)
        self.cli(*cmd)
        target.write_bytes(raw)
        (self.root / "linked").symlink_to(self.root, target_is_directory=True)
        self.cli(*[a.replace("=target", "=linked/target") for a in cmd], code=2)
        original = target.rename(self.root / "kept")
        target.symlink_to(original)
        self.cli(*cmd, code=2)
        target.unlink()
        os.link(original, target)
        self.cli(*cmd, code=2)
        target.unlink()
        os.mkfifo(target)
        # Avoid the snapshot helper trying to read a pipe.
        result = subprocess.run([sys.executable, "-B", CLI, *cmd], cwd=self.root, capture_output=True, timeout=8)
        self.assertEqual((result.returncode, result.stdout), (2, b""))


if __name__ == "__main__":
    unittest.main()
