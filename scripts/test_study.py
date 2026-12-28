"""Test the study materials and empty plan. No participant sessions or grading."""
import copy
import hashlib
import itertools
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
FILES = ROOT / "software-engineering/evals/m7"
CASES = ("receipt", "chart", "assets", "handoff", "review", "alerts")
ARMS = ("native", "pilot", "simplified")
REVISION = "90aeb664d4aa96a8480271b827959c72f256054aa7aa9f56064c2c40faf22346"
NO_GRANT = dict(participant_sessions=0, additional_usd=0, integrations=False, scheduling=False)


class Study(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        self.tmp = Path(sandbox.name)

    def cli(self, *args, code=0, tool="study.py"):
        cmd = [sys.executable, "-B", str(ROOT / "scripts" / tool), *args]
        proc = subprocess.run(cmd, cwd=self.tmp, capture_output=True, encoding="utf-8", timeout=10)
        self.assertEqual(proc.returncode, code, proc.stderr)
        if code == 2:
            self.assertEqual(proc.stdout, "")
            self.assertNotIn("can't open file", proc.stderr)
            self.assertNotIn("Traceback", proc.stderr)
            return proc.stderr
        self.assertEqual(proc.stderr, "")
        if args[0] in ("preview", "rubric") and args[1] == "chart":
            self.assertIn("空白图表", proc.stdout)
        return json.loads(proc.stdout)

    def test_prospective_budget_never_grants_any_sessions(self):
        out = self.cli("check")
        self.assertEqual(out["status"], "FROZEN")
        self.assertEqual(out["version"], "m7-v1")
        self.assertEqual(out["authorization"], NO_GRANT)
        self.assertEqual(out["observations"], 0)
        self.assertEqual(out["material_revision"], REVISION)
        self.assertRegex(out["study_id"], "^[0-9a-f]{64}$")
        self.assertEqual(out["prospective"], dict(
            attempts_per_cell=1, follow_ups=0, retries=0, seconds_per_attempt=180,
            tokens_per_attempt=6000, additional_usd=0, attempts=18, seconds=3240, tokens=108000))
        self.assertEqual(list(self.tmp.iterdir()), [])

    def test_balanced_rounds_cover_all_cases_and_permutations(self):
        order = self.cli("check")["allocation"]
        self.assertEqual(tuple(row[0] for row in order), CASES)
        self.assertCountEqual([tuple(row[1:]) for row in order], itertools.permutations(ARMS))
        for group in (order[::2], order[1::2]):
            for column in range(1, 4):
                self.assertCountEqual([row[column] for row in group], ARMS)

    def test_no_execution_grading_or_schedule_surface(self):
        for args in [("run",), ("start",), ("schedule",), ("grade",), ("check", "--approve"),
                     ("preview", "receipt", "pilot", "--execute"), ("preview", "T1", "native"),
                     ("preview", "chart", "custom"), ("rubric", "../cases.md")]:
            with self.subTest(args=args):
                self.assertIn("usage: study.py", self.cli(*args, code=2))
        self.assertEqual(list(self.tmp.iterdir()), [])

    def test_empty_export_replays_in_m6_without_an_outcome(self):
        data = self.cli("plan")
        self.assertEqual(data["runs"], [])
        plan = data["plan"]
        self.assertTrue(plan["synthetic"])
        self.assertEqual(plan["revision"], REVISION)
        self.assertEqual(plan["changes"], [])
        self.assertEqual(set(plan["arms"]), set(ARMS))
        self.assertEqual(tuple(c["id"] for c in plan["cases"]), CASES)
        self.assertEqual(plan["controls"]["tools"], [])
        self.assertEqual(plan["controls"]["model"], "gpt-5.4")
        self.assertEqual(plan["controls"]["budget_seconds"], 180)
        self.assertEqual(plan["controls"]["budget_tokens"], 6000)
        path = self.tmp / "plan.json"
        path.write_text(json.dumps(data))
        self.assertEqual(self.cli("check", "--plan", path), self.cli("check"))
        summary = self.cli("compare", path, tool="pilot.py", code=1)
        self.assertEqual(summary["status"], "NOT_VERIFIED")
        self.assertEqual(summary["attempts"], [])
        self.assertEqual(summary["totals"], {})
        self.assertEqual(set(summary["excluded"]), set(CASES))
        self.assertTrue(all(len(reasons) == 3 for reasons in summary["excluded"].values()))

    def test_a_changed_plan_or_any_observation_is_out_of_scope(self):
        original = self.cli("plan")
        path = self.tmp / "stale.json"
        for change in (lambda d: d["runs"].append({"secret": "DONT_ECHO"}),
                       lambda d: d["plan"]["cases"].pop(),
                       lambda d: d["plan"]["cases"][0]["criteria"][0].update(expected="easy"),
                       lambda d: d["plan"]["controls"].update(budget_tokens=6000.0),
                       lambda d: d["plan"]["arms"].update(native="changed"),
                       lambda d: d["plan"].update(synthetic=False),
                       lambda d: d.update(authorized=True)):
            data = copy.deepcopy(original)
            change(data)
            path.write_text(json.dumps(data))
            before = path.read_bytes()
            error = self.cli("check", "--plan", path, code=2)
            self.assertNotIn("DONT_ECHO", error)
            self.assertEqual(path.read_bytes(), before)
        self.cli("check", "--plan", self.tmp / "missing.json", code=2)

    def test_repeated_conflicting_or_linked_plans_are_rejected(self):
        path = self.tmp / "plan.json"
        path.write_text(json.dumps(self.cli("plan")))
        also = self.tmp / "another.json"
        also.write_text('{"runs":[{}],' + path.read_text()[1:])
        self.cli("check", "--plan", also, code=2)
        self.cli("check", "--plan", also, "--plan", path, code=2)
        link = self.tmp / "linked"
        link.symlink_to(path)
        self.cli("check", "--plan", link, code=2)

    def test_only_the_treatment_changes_across_the_three_previews(self):
        tasks = json.loads((FILES / "tasks.json").read_text(encoding="utf-8"))
        rules = json.loads((FILES / "protocol.json").read_text(encoding="utf-8"))
        study_id = self.cli("check")["study_id"]
        hashes = set()
        for index, key in enumerate(CASES):
            task = tasks[key]
            self.assertEqual(task["language"], ("en", "zh")[index % 2])
            records = "\n".join(f"[{k}] {v}" for k, v in task["records"].items())
            for arm in ARMS:
                with self.subTest(key=key, arm=arm):
                    view = self.cli("preview", key, arm)
                    self.assertEqual(view["status"], "PREVIEW_ONLY")
                    self.assertEqual(view["authorization"], NO_GRANT)
                    self.assertEqual(view["study_id"], study_id)
                    treatment = rules["workflows"][arm]
                    if arm == "pilot":
                        treatment += " " + rules["pilot_routes"][task["route"]]
                    self.assertEqual(view["prompt"], "\n\n".join(
                        [rules["common"], treatment, task["request"], records]))
                    self.assertEqual(set(view), {"prompt", "prompt_sha256", "status",
                                                 "authorization", "study_id"})
                    checksum = hashlib.sha256(view["prompt"].encode()).hexdigest()
                    self.assertEqual(view["prompt_sha256"], checksum)
                    hashes.add(checksum)
        self.assertEqual(len(hashes), 18)

    def test_grader_view_has_no_assignment_or_prejudged_answer(self):
        rubric = json.loads((FILES / "rubric.json").read_text(encoding="utf-8"))
        tasks = json.loads((FILES / "tasks.json").read_text(encoding="utf-8"))
        plan = self.cli("plan")["plan"]
        for case in plan["cases"]:
            key = case["id"]
            sheet = self.cli("rubric", key)
            self.assertEqual(sheet["status"], "GRADER_ONLY")
            self.assertEqual(sheet["authorization"], NO_GRANT)
            self.assertEqual(sheet["request"], tasks[key]["request"])
            self.assertEqual(sheet["records"], tasks[key]["records"])
            self.assertEqual(sheet["instructions"], rubric["instructions"])
            self.assertEqual(sheet["method"], "independent-human-m7-v1")
            self.assertEqual(sheet["source"], "external")
            self.assertEqual(sheet["criteria"], case["criteria"])
            self.assertEqual(len(case["criteria"]), 5)
            for token in ("allocation", "workflows", "pilot_routes", "route", "arm", "result",
                          "score", "answer", "model", "variant", *ARMS):
                self.assertNotIn(json.dumps(token), json.dumps(sheet))
            for item, required in zip(sheet["criteria"], rubric["common"] + rubric["cases"][key]):
                self.assertEqual({k: item[k] for k in ("id", "expected")}, required)

    def test_each_source_is_pinned_independently_of_an_export(self):
        import study
        folder = shutil.copytree(FILES, self.tmp / "m7")
        study.build(folder)
        for name in ("protocol", "tasks", "rubric"):
            path = folder / (name + ".json")
            original = path.read_bytes()
            altered = json.loads(original)
            if name == "tasks":
                altered["receipt"]["records"]["R1"] = "DONT_ECHO"
            elif name == "rubric":
                altered["common"][0]["expected"] = "DONT_ECHO"
            else:
                altered["authorization"]["participant_sessions"] = 1
            for payload in (json.dumps(altered), '{"a":1,"a":2}', '[]', '{}'):
                path.write_text(payload)
                with self.assertRaises(ValueError):
                    study.build(folder)
            path.unlink()
            with self.assertRaises((OSError, ValueError)):
                study.build(folder)
            path.symlink_to(FILES / path.name)
            with self.assertRaises(ValueError):
                study.build(folder)
            path.unlink()
            path.write_bytes(original)
        alias = self.tmp / "alias"
        alias.symlink_to(folder, target_is_directory=True)
        with self.assertRaises(ValueError):
            study.build(alias)

    def test_only_reviewed_prompt_assembly_is_valid(self):
        from unittest.mock import patch
        import study
        with patch.object(study, "prompt", return_value="unreviewed instructions"):
            with self.assertRaisesRegex(ValueError, "drift"):
                study.build(FILES)


if __name__ == "__main__":
    unittest.main()
