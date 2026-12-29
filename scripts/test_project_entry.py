"""Operator checks for starting or resuming Orchard. All writes stay in temporary projects."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from check_m1a import DOMAIN, regular
from test_csv_exercise import DEMO
from test_csv_rehearsal import Orchard

PROJECT = DOMAIN / "examples/orchard"
RECORDS = (PROJECT / "spec.md", PROJECT / "plan.md")
PREVIEW = (*RECORDS, PROJECT / "preview.py", PROJECT / "check_preview.py")


class NewProject(unittest.TestCase):
    def test_first_increment_in_a_separate_empty_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # The operator exercises a separate, two-file grant after the brief.
            self.assertEqual(list(root.iterdir()), [])
            test = root / "test_importer.py"
            test.write_bytes(regular(DOMAIN, DEMO / test.name))
            loader = root / "importer.py"
            loader.write_bytes(b"def load(lines):\n    return []\n")

            def run():
                return subprocess.run([sys.executable, "-E", "-s", "-B", test.name, "-v"],
                                      cwd=root, capture_output=True, text=True)

            red = run()
            self.assertEqual(red.returncode, 1, red.stderr)
            self.assertIn("FAIL: test_order ", red.stderr)
            self.assertIn("AssertionError:", red.stderr)
            self.assertIn("FAILED (failures=1)", red.stderr)
            loader.write_bytes(b"import csv\n\ndef load(lines):\n    return list(csv.DictReader(lines))\n")
            for _ in range(2):
                green = run()
                self.assertEqual(green.returncode, 0, green.stderr)
                self.assertIn("Ran 2 tests", green.stderr)
                self.assertTrue(green.stderr.rstrip().endswith("\nOK"), green.stderr)
            self.assertEqual(set(root.iterdir()), {test, loader})
            self.assertEqual(test.read_bytes(), regular(DOMAIN, DEMO / test.name))


class ExistingProject(Orchard):
    def setUp(self):
        self.prepare(*RECORDS)

    def test_current_records_and_baseline_with_and_without_local_work(self):
        for dirty in (False, True):
            if dirty:
                self.add_local_work()
            with self.subTest(dirty=dirty):
                status = "MM note.md\n?? idea.md\n" if dirty else ""
                self.assertEqual(self.git("status", "--porcelain"), status)
                before = self.snapshot()
                for record in RECORDS:
                    self.assertEqual((self.project / record.name).read_bytes(), regular(DOMAIN, record))
                self.success(2, "test_importer.py")
                self.print_failure()
                self.assertEqual(self.snapshot(), before)

    def test_required_check_cannot_start_then_recovers(self):
        self.add_local_work()
        before = self.snapshot()
        path = self.project / "test_importer.py"
        saved = path.rename(self.root / path.name)
        partial = self.snapshot()
        missing = self.python(path.name)
        self.assertEqual(missing.returncode, 2, missing.stderr)
        self.assertIn("test_importer.py", missing.stderr)
        self.assertNotIn("Ran ", missing.stderr)
        self.assertEqual(self.snapshot(), partial)
        saved.rename(path)
        self.success(2, path.name)
        self.print_failure()
        self.assertEqual(self.snapshot(), before)


class UnfamiliarProject(Orchard):
    def setUp(self):
        self.prepare(*PREVIEW)
        self.add_local_work()

    def test_preview_order_and_failure_from_stdin(self):
        before = self.snapshot()
        self.success(2, "test_importer.py")
        self.success(2, "check_preview.py")
        for data, code, stdout, stderr in (
            ("id,name\n7,A\n2,B\n5,C\n", 0, '["7", "2", "5"]\n', ""),
            ("name,id\nA,7\nB,\n", 1, "", "missing id\n"),
            ("name,id\nA,7\nB\n", 1, "", "missing id\n"),
            # Defect in the unchanged loader. This observation contradicts AC1.
            ("id,id\n7,2\n", 0, '["2"]\n', ""),
        ):
            with self.subTest(data=data):
                run = self.python("preview.py", stdin=data)
                self.assertEqual((run.returncode, run.stdout, run.stderr), (code, stdout, stderr))
        self.print_failure()
        self.assertEqual(self.snapshot(), before)

    def test_order_alone_misses_a_removed_guard(self):
        # Operator mutation only. Hold the project and the reader's evidence fixed.
        before = self.snapshot()
        weak = self.root / "weak"
        weak.mkdir()
        for name in ("importer.py", "preview.py", "check_preview.py"):
            (weak / name).write_bytes((self.project / name).read_bytes())
        caller = weak / "preview.py"
        caller.write_bytes(caller.read_bytes().replace(b"if not all(ids):", b"if False:"))
        order = self.python("check_preview.py", "Preview.test_order", cwd=weak)
        self.assertEqual(order.returncode, 0, order.stderr)
        self.assertIn("Ran 1 test", order.stderr)
        full = self.python("check_preview.py", cwd=weak)
        self.assertEqual(full.returncode, 1, full.stderr)
        self.assertIn("FAIL: test_missing_id ", full.stderr)
        self.assertEqual(full.stderr.count("AssertionError: ValueError not raised"), 2)
        self.assertEqual(self.snapshot(), before)


if __name__ == "__main__":
    unittest.main()
