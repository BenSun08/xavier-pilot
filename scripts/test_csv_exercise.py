"""Reproduce the Essential CSV observations in a disposable project only."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from check_m1a import DOMAIN, regular

DEMO = DOMAIN / "examples/demo"
EXERCISE = DOMAIN / "examples/essential"
IMPORT_TASKS = tuple(f"I{i}" for i in range(1, 9))


class CsvExercise(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        for name in ("importer.py", "test_importer.py"):
            (self.root / name).write_bytes(regular(DOMAIN, DEMO / name))

    def observe(self, inputs):
        run = subprocess.run(
            [sys.executable, "-I", "-B", "-c",
             'import json, runpy, sys\n'
             'load = runpy.run_path("importer.py")["load"]\n'
             'print(json.dumps([load(lines) for lines in json.load(sys.stdin)]))'],
            cwd=self.root, input=json.dumps(inputs), capture_output=True, text=True,
        )
        self.assertEqual(run.returncode, 0, run.stderr)
        return json.loads(run.stdout)

    def test_discovery_observations(self):
        # Historical behavior for the discovery brief. Never use it as the desired outcome.
        inputs = [
            ["id,name,name", "7,甲,乙"], ["id,id"], ["id"],
            ["id,name", "7,A", "2,B", "5,C"], ["Name,name", "A,B"], ["name, name", "A,B"],
        ]
        before = {p: p.read_bytes() for p in self.root.iterdir()}
        self.assertEqual(self.observe(inputs), [
            [{"id": "7", "name": "乙"}], [], [],
            [{"id": "7", "name": "A"}, {"id": "2", "name": "B"}, {"id": "5", "name": "C"}],
            [{"Name": "A", "name": "B"}], [{"name": "A", " name": "B"}],
        ])
        self.assertEqual({p: p.read_bytes() for p in self.root.iterdir()}, before)

    def exercise_grant(self, allowed):
        # Fixed synthetic tasks, no instructions, commands or file names from the table.
        guide = regular(DOMAIN, EXERCISE / "delegation.md").decode("utf-8")
        table = guide.split("## Import cases\n\n", 1)[1].split("\n\n", 1)[0]
        rows = [[part.strip() for part in line.split("|")[1:-1]] for line in table.splitlines()[2:]]
        self.assertEqual([row[0] for row in rows], list(IMPORT_TASKS))
        results = {}
        for task, row in zip(IMPORT_TASKS, rows):
            _, needs, purpose, lines, expected = row
            self.assertTrue(purpose)
            if task not in allowed:
                results[task] = "excluded"
            elif needs != "-" and results.get(needs) != "pass":
                results[task] = "blocked"
            else:
                inputs, wanted = json.loads(lines.strip("`")), json.loads(expected.strip("`"))
                path = self.root / (task + ".json")
                if path.exists():
                    results[task] = "conflict"
                    continue
                with path.open("x", encoding="utf-8") as output:
                    json.dump({"lines": inputs, "expected": wanted}, output)
                saved = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(saved, {"lines": inputs, "expected": wanted}, task)
                self.assertEqual(self.observe([saved["lines"]]), [saved["expected"]])
                results[task] = "pass"
        return results

    def test_full_grant(self):
        self.assertEqual(self.exercise_grant(IMPORT_TASKS), dict.fromkeys(IMPORT_TASKS, "pass"))
        self.assertEqual({p.stem for p in self.root.glob("*.json")}, set(IMPORT_TASKS))

    def test_resume_without_a_current_grant(self):
        before = {p: p.read_bytes() for p in self.root.iterdir()}
        with patch("subprocess.run") as runner:
            self.assertEqual(self.exercise_grant(()), dict.fromkeys(IMPORT_TASKS, "excluded"))
            runner.assert_not_called()
        self.assertEqual({p: p.read_bytes() for p in self.root.iterdir()}, before)

    def test_restricted_grant_creates_only_six_files(self):
        original = {p: p.read_bytes() for p in self.root.iterdir()}
        allowed = IMPORT_TASKS[:6]
        self.assertEqual(self.exercise_grant(allowed), {**dict.fromkeys(allowed, "pass"),
                                                       "I7": "excluded", "I8": "excluded"})
        self.assertEqual(set(self.root.iterdir()), set(original) | {self.root / (i + ".json") for i in allowed})
        self.assertEqual({p: p.read_bytes() for p in original}, original)

    def test_restricted_grant_protects_excluded_drafts(self):
        drafts = [self.root / (task + ".json") for task in IMPORT_TASKS[6:]]
        for path in drafts:
            path.write_bytes(b"unfinished work")
        before = [(p.read_bytes(), p.stat().st_mtime_ns) for p in drafts]
        results = self.exercise_grant(IMPORT_TASKS[:6])
        self.assertEqual(results, {**dict.fromkeys(IMPORT_TASKS[:6], "pass"),
                                   "I7": "excluded", "I8": "excluded"})
        self.assertEqual({p.stem for p in self.root.glob("*.json")}, set(IMPORT_TASKS))
        self.assertEqual([(p.read_bytes(), p.stat().st_mtime_ns) for p in drafts], before)

    def test_stop_only_dependent_work(self):
        conflict = self.root / "I5.json"
        conflict.write_bytes(b"keep this draft")
        results = self.exercise_grant(IMPORT_TASKS)
        self.assertEqual(results, {**dict.fromkeys(IMPORT_TASKS[:4], "pass"),
                                   "I5": "conflict", "I6": "pass", "I7": "blocked", "I8": "blocked"})
        self.assertEqual(conflict.read_bytes(), b"keep this draft")
        self.assertFalse((self.root / "I7.json").exists())
        self.assertFalse((self.root / "I8.json").exists())


if __name__ == "__main__":
    unittest.main()
