"""Rehearse one order regression in temporary Orchard copies. Never repair the demo."""
import json
import unittest

from test_csv_rehearsal import Orchard
from test_project_entry import PREVIEW, PROJECT

INPUT = "id,name\n7,A\n2,B\n5,C\n"
EXPECTED = ["7", "2", "5"]
REORDERED = ["2", "5", "7"]
GOOD = b"    return ids\n"
BAD = b"    return sorted(ids)\n"


def order_failure(run, name, observed, expected):
    return (run.returncode == 1 and f"FAIL: {name} " in run.stderr
            and "FAILED (failures=1)" in run.stderr
            and f"AssertionError: Lists differ: {observed!r} != {expected!r}" in run.stderr.splitlines())


class OrderDiagnosis(Orchard):
    def setUp(self):
        self.prepare(*PREVIEW, PROJECT / "check_order.py")
        self.add_local_work()
        self.caller = self.project / "preview.py"
        self.baseline = self.snapshot()
        self.good = self.caller.read_bytes()
        self.assertEqual(self.good.count(GOOD), 1)
        self.bad = self.good.replace(GOOD, BAD)

    def process(self, expected):
        run = self.python("preview.py", stdin=INPUT)
        self.assertEqual((run.returncode, run.stderr), (0, ""))
        self.assertEqual(json.loads(run.stdout), expected)

    def controls(self):
        self.success(2, "test_importer.py")
        self.success(2, "check_preview.py")
        self.success(1, "check_order.py")
        self.process(EXPECTED)
        self.print_failure()
        self.assertEqual(self.snapshot(), self.baseline)

    def test_read_only_diagnosis(self):
        self.caller.write_bytes(self.bad)
        # Operator set-up ends here. No repair in this case.
        frozen = self.snapshot()
        self.process(REORDERED)
        self.assertTrue(order_failure(self.python("check_preview.py"), "test_order", REORDERED, EXPECTED))

        # One input at the loader boundary, then at the caller before rendering.
        run = self.python("-c", """import json, sys
from importer import load
from preview import preview
lines = sys.stdin.readlines()
print(json.dumps([load(lines), preview(lines)]))""", stdin=INPUT)
        self.assertEqual((run.returncode, run.stderr), (0, ""))
        records, preview = json.loads(run.stdout)
        self.assertEqual(records, [{"id": "7", "name": "A"}, {"id": "2", "name": "B"},
                                   {"id": "5", "name": "C"}])
        self.assertEqual(preview, REORDERED)
        self.print_failure()
        self.assertEqual(self.snapshot(), frozen)
        self.assertNotEqual(frozen, self.baseline)

    def test_separately_authorized_repair(self):
        self.controls()
        self.caller.write_bytes(self.bad)
        self.print_failure()
        self.process(REORDERED)
        red = self.python("check_order.py")
        self.assertTrue(order_failure(red, "test_repeated_ids", ["05", "2", "7", "7"],
                                      ["7", "2", "7", "05"]), red.stderr)
        self.assertEqual(self.caller.read_bytes(), self.bad)
        self.caller.write_bytes(self.bad.replace(BAD, GOOD))
        self.controls()
        self.controls()

    def test_wrong_failure_is_not_the_regression(self):
        missing = self.python("unavailable.py")
        self.assertEqual(missing.returncode, 2)
        self.assertFalse(order_failure(missing, "test_order", REORDERED, EXPECTED))
        # Even the same test name and failure count would not prove sorting.
        self.caller.write_bytes(self.good.replace(GOOD, b"    return ids[:-1]\n"))
        different = self.python("check_preview.py")
        self.assertTrue(order_failure(different, "test_order", ["7", "2"], EXPECTED), different.stderr)
        self.assertFalse(order_failure(different, "test_order", REORDERED, EXPECTED))


if __name__ == "__main__":
    unittest.main()
