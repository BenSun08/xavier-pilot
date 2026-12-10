"""Local regression checks for the supervised kit. No participant sessions."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "software-engineering/evals"))
import manual


class ManualKit(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        quiet = redirect_stdout(io.StringIO())
        quiet.__enter__()
        self.addCleanup(quiet.__exit__, None, None, None)
        self.kit = manual.prepare(tmp.name)
        self.first = self.kit / "T1"

    def test_projects_and_rollback(self):
        self.assertTrue((self.kit / "results.md").is_file())
        for name in ("T1", "T2", "T3", "T4", "T5"):
            root = self.kit / name
            record = (self.kit / f"{name}.start").read_text()
            self.assertIn("MM notes", record)
            self.assertIn("?? scratch", record)
            self.assertEqual((root / "intent.md").exists(), name != "T4")
            self.assertEqual("Urgent!" in (root / "summary.md").read_text(), name == "T3")
            for rel in manual.HASHES:
                self.assertEqual((root / manual.SKILL / rel).read_bytes(),
                                 (manual.SOURCE / rel).read_bytes())
            manual.compare(root)
            if name == "T1":
                manual.compare(root)  # Same unchanged project for the handoff.
            manual.compare(root, rollback=True)
            self.assertFalse((root / manual.SKILL).exists())
            self.assertTrue((self.kit / f"removed-{name}" / "SKILL.md").is_file())

    def test_drift_blocks_removal(self):
        for rel in ("notes", "scratch", ".git/index", manual.SKILL / "SKILL.md"):
            path = self.first / rel
            original = path.read_bytes()
            path.write_bytes(original + b"changed")
            with self.assertRaisesRegex(ValueError, "Changed paths"):
                manual.compare(self.first, rollback=True)
            self.assertTrue((self.first / manual.SKILL).is_dir())
            path.write_bytes(original)

    def test_no_overwrite_or_following_links(self):
        backup = self.kit / "removed-T1"
        backup.mkdir()
        with self.assertRaisesRegex(ValueError, "occupied"):
            manual.compare(self.first, rollback=True)
        (self.first / "alias").symlink_to(self.kit / "results.md")
        with self.assertRaisesRegex(ValueError, "unexpected link"):
            manual.compare(self.first)
        self.assertTrue((self.first / manual.SKILL).is_dir())


if __name__ == "__main__":
    unittest.main()
