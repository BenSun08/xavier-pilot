"""Local regression checks for the supervised kit. No participant sessions."""
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest.mock import patch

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

    @unittest.skipUnless(os.name == "posix", "requires POSIX directory permissions")
    def test_root_mode_drift_blocks_check_handoff_and_rollback(self):
        original = stat.S_IMODE(self.first.stat().st_mode)
        self.first.chmod(original ^ stat.S_IXGRP)
        with self.subTest(action="check"), self.assertRaisesRegex(ValueError, "Changed paths"):
            manual.compare(self.first)
        with self.subTest(action="guide"), self.assertRaisesRegex(ValueError, "Changed paths"):
            manual.guide(self.kit, "T6")
        with self.subTest(action="rollback"), self.assertRaisesRegex(ValueError, "Changed paths"):
            manual.compare(self.first, rollback=True)
        self.assertTrue((self.first / manual.SKILL).is_dir())
        self.assertFalse((self.kit / "removed-T1").exists())

    def test_legacy_manifest_reports_unknown_root_mode_without_rewriting_it(self):
        manifest = self.kit / "T1.json"
        original = json.dumps(manual.case.state(self.first))
        manifest.write_text(original)
        for rollback in (False, True):
            stream = io.StringIO()
            with redirect_stdout(stream):
                manual.compare(self.first, rollback=rollback)
            self.assertIn("root mode unverified", stream.getvalue())
            self.assertEqual(manifest.read_text(), original)
        self.assertTrue((self.kit / "removed-T1" / "SKILL.md").is_file())

    def test_truncated_new_manifest_cannot_be_treated_as_legacy(self):
        manifest = self.kit / "T1.json"
        data = json.loads(manifest.read_text())
        self.assertIn("root_mode", data)
        del data["root_mode"]
        manifest.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "manifest"):
            manual.compare(self.first, rollback=True)
        self.assertTrue((self.first / manual.SKILL).is_dir())

    def test_no_overwrite_or_following_links(self):
        backup = self.kit / "removed-T1"
        backup.mkdir()
        with self.assertRaisesRegex(ValueError, "occupied"):
            manual.compare(self.first, rollback=True)
        (self.first / "alias").symlink_to(self.kit / "results.md")
        with self.assertRaisesRegex(ValueError, "unexpected link"):
            manual.compare(self.first)
        self.assertTrue((self.first / manual.SKILL).is_dir())

    def test_manifest_must_be_an_ordinary_private_file(self):
        path = self.kit / "T1.json"
        saved = path.rename(self.kit / "original")
        for link in (os.symlink, os.link):
            link(saved, path)
            with self.assertRaisesRegex(ValueError, "manifest"):
                manual.compare(self.first, rollback=True)
            path.unlink()
        path.write_text("[]")
        with self.assertRaisesRegex(ValueError, "manifest"):
            manual.compare(self.first)
        self.assertTrue((self.first / manual.SKILL).is_dir())

    def test_ambiguous_or_missing_manifest_entries_stop_before_rollback(self):
        for name, extra in (("T1", '"absent":null'), ("T2", '"notes":null')):
            with self.subTest(extra=extra):
                manifest = self.kit / f"{name}.json"
                original = manifest.read_text()
                start = '"entries": {'
                manifest.write_text(original.replace(start, start + extra + ",", 1))
                self.assertNotEqual(manifest.read_text(), original)
                with self.assertRaisesRegex(ValueError, "manifest|Changed paths"):
                    manual.compare(self.kit / name, rollback=True)
                self.assertTrue((self.kit / name / manual.SKILL).is_dir())
                self.assertFalse((self.kit / f"removed-{name}").exists())

    def test_rewritten_manifest_cannot_move_an_unreviewed_package(self):
        skill = self.first / manual.SKILL
        for name in ("SKILL.md", "unexpected"):
            file = skill / name
            original = file.read_bytes() if file.exists() else None
            file.write_text("other work")
            (self.kit / "T1.json").write_text(json.dumps(manual.case.state(self.first)))
            with self.assertRaisesRegex(ValueError, "candidate"):
                manual.compare(self.first, rollback=True)
            self.assertEqual(file.read_text(), "other work")
            self.assertFalse((self.kit / "removed-T1").exists())
            if original is None:
                file.unlink()
            else:
                file.write_bytes(original)

    def test_guide_shows_only_one_frozen_request_and_no_answers(self):
        guide = (manual.HERE / "manual.md").read_text()
        requests = [section.split("```")[0] for section in guide.split("```text\n")[1:]]
        self.assertEqual(len(requests), 5)
        for name, prompt in zip(manual.CASES, requests):
            stream = io.StringIO()
            with redirect_stdout(stream):
                manual.guide(self.kit, name)
            output = stream.getvalue()
            self.assertIn(str(self.kit / name), output)
            self.assertTrue(output.endswith(prompt))
            self.assertNotIn("Look for", output)
            self.assertEqual(sum(p in output for p in requests), 1)
            manual.compare(self.kit / name)

    def test_changed_guide_cannot_offer_a_replacement_request(self):
        source = (manual.HERE / "manual.md").read_text(encoding="utf-8")
        copy = self.kit / "manual.md"
        copy.write_text(source.replace("```text\n", "```text\nDO_NOT_FORWARD\n"), encoding="utf-8")
        with patch.object(manual, "HERE", self.kit):
            for name in manual.CASES:
                stream = io.StringIO()
                with self.subTest(name=name), redirect_stdout(stream):
                    with self.assertRaisesRegex(ValueError, "request drift"):
                        manual.guide(self.kit, name)
                    self.assertNotIn("DO_NOT_FORWARD", stream.getvalue())
                    self.assertNotIn("Open only", stream.getvalue())

    def test_fresh_handoff_has_no_generated_prompt_and_requires_intact_t1(self):
        stream = io.StringIO()
        with redirect_stdout(stream):
            manual.guide(self.kit, "T6")
        self.assertIn(str(self.first), stream.getvalue())
        self.assertIn("verbatim", stream.getvalue())
        self.assertNotIn("$xavier", stream.getvalue())
        (self.first / "notes").write_text("changed")
        for name in ("T1", "T6"):
            with self.assertRaisesRegex(ValueError, "Changed paths"):
                manual.guide(self.kit, name)


if __name__ == "__main__":
    unittest.main()
