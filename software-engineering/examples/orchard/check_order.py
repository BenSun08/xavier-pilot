"""Orchard regression for the preview process, run beside preview.py and importer.py."""
import json
from pathlib import Path
import subprocess
import sys
import unittest


class Order(unittest.TestCase):
    def test_repeated_ids(self):
        run = subprocess.run(
            [sys.executable, "-E", "-s", "-B", Path(__file__).with_name("preview.py")],
            input="id,name\n7,A\n2,B\n7,C\n05,D\n", text=True, capture_output=True, timeout=10,
        )
        self.assertEqual((run.returncode, run.stderr), (0, ""))
        self.assertEqual(json.loads(run.stdout), ["7", "2", "7", "05"])


if __name__ == "__main__":
    unittest.main()
