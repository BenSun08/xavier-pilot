"""Reproduce the Essential CSV observations in a disposable project only."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from check_m1a import DOMAIN, regular

DEMO = DOMAIN / "examples/demo"


class CsvExercise(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        for name in ("importer.py", "test_importer.py"):
            (self.root / name).write_bytes(regular(DOMAIN, DEMO / name))

    def test_discovery_observations(self):
        # Historical behavior for the discovery brief. Never use it as the desired outcome.
        inputs = [
            ["id,name,name", "7,甲,乙"], ["id,id"], ["id"],
            ["id,name", "7,A", "2,B", "5,C"], ["Name,name", "A,B"], ["name, name", "A,B"],
        ]
        before = {p: p.read_bytes() for p in self.root.iterdir()}
        run = subprocess.run(
            [sys.executable, "-I", "-B", "-c",
             'import json, runpy, sys\n'
             'load = runpy.run_path("importer.py")["load"]\n'
             'print(json.dumps([load(lines) for lines in json.load(sys.stdin)]))'],
            cwd=self.root, input=json.dumps(inputs), capture_output=True, text=True,
        )
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(json.loads(run.stdout), [
            [{"id": "7", "name": "乙"}], [], [],
            [{"id": "7", "name": "A"}, {"id": "2", "name": "B"}, {"id": "5", "name": "C"}],
            [{"Name": "A", "name": "B"}], [{"name": "A", " name": "B"}],
        ])
        self.assertEqual({p: p.read_bytes() for p in self.root.iterdir()}, before)


if __name__ == "__main__":
    unittest.main()
