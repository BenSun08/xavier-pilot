"""Check the actual verifier and disposable copies, never a discovery directory."""
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from verifier_copy import COPY, DOMAIN, ROLE, SOURCE, check


def copy_fixture(source, destination):
    if check(source) != "unchanged":
        raise ValueError("missing repository copy")
    (destination / SOURCE).parent.mkdir(parents=True)
    shutil.copyfile(source / SOURCE, destination / SOURCE)
    shutil.copytree(source / "skills" / ROLE, destination / "skills" / ROLE, symlinks=True)


class VerifierCopy(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.domain = self.root / "domain"
        self.skill = self.domain / "skills" / ROLE
        self.copy = self.skill / COPY
        copy_fixture(DOMAIN, self.domain)

    def test_never_copy_an_unchecked_source(self):
        (self.skill / "unexpected").symlink_to(self.root, target_is_directory=True)
        with patch("shutil.copyfile") as read, patch("shutil.copytree") as tree:
            with self.assertRaises(ValueError):
                copy_fixture(self.domain, self.root / "other")
            read.assert_not_called()
            tree.assert_not_called()

    def test_isolation_and_exact_directory_name(self):
        with self.assertRaises(ValueError):
            check(isolated=DOMAIN / "skills" / ROLE)
        wrong = shutil.copytree(self.skill, self.root / ROLE.upper())
        with self.assertRaises(ValueError):
            check(isolated=wrong)
        alias = self.root / "alias"
        alias.symlink_to(self.domain / "skills", target_is_directory=True)
        with self.assertRaises((ValueError, OSError)):
            check(isolated=alias / ROLE)

    def test_standalone_package(self):
        self.assertEqual(check(), "unchanged")
        standalone = shutil.copytree(self.skill, self.root / ROLE)
        self.assertEqual(check(isolated=standalone), "unchanged")
        self.assertEqual({p.relative_to(standalone) for p in standalone.rglob("*")},
                         {Path("SKILL.md"), COPY.parent, COPY})
        for relative in ["SKILL.md", COPY]:
            path = standalone / relative
            original = path.read_bytes()
            path.write_bytes(original + b"edit")
            with self.assertRaises(ValueError):
                check(isolated=standalone)
            self.assertEqual(path.read_bytes(), original + b"edit")
            path.write_bytes(original)
        (standalone / COPY).rename(self.root / "kept")
        self.assertEqual(check(isolated=standalone), "missing")
        with self.assertRaises(ValueError):
            check(isolated=standalone, fill=True)
        self.assertFalse((standalone / COPY).exists())

    def test_preview_fill_and_second_run(self):
        self.copy.parent.rename(self.root / "kept")
        self.assertEqual(check(self.domain), "missing")
        self.assertFalse(self.copy.parent.exists())
        self.assertEqual(check(self.domain, fill=True), "created")
        before = self.copy.stat()
        self.assertEqual(check(self.domain, fill=True), "unchanged")
        self.assertEqual(self.copy.read_bytes(), (self.domain / SOURCE).read_bytes())
        self.assertEqual(self.copy.stat().st_ino, before.st_ino)
        self.assertEqual(self.copy.stat().st_mtime_ns, before.st_mtime_ns)

    def refused(self):
        for fill in (False, True):
            with self.assertRaises((OSError, ValueError)):
                check(self.domain, fill=fill)

    def test_modified_copy_is_never_replaced(self):
        self.copy.write_text("local edits")
        self.refused()
        self.assertEqual(self.copy.read_text(), "local edits")

    def test_wrong_role_cannot_receive_shared_rules(self):
        entry = self.skill / "SKILL.md"
        entry.write_text(entry.read_text().replace("name: " + ROLE, "name: xavier-pilot"))
        self.copy.rename(self.root / "kept")
        self.refused()
        self.assertFalse(self.copy.exists())

    def test_extra_file_or_wrong_case(self):
        self.copy.with_name("extra.md").write_text("keep")
        self.refused()
        self.copy.with_name("extra.md").rename(self.root / "kept")
        self.copy.rename(self.root / "move")
        wrong = self.copy.with_name(COPY.name.upper())
        (self.root / "move").rename(wrong)
        self.refused()
        if not self.copy.exists():
            shutil.copyfile(wrong, self.copy)
            self.refused()

    def test_linked_files_and_directories(self):
        for path in (self.copy, self.domain / SOURCE, self.copy.parent, self.skill,
                     self.domain / "skills", self.domain / SOURCE.parent):
            with self.subTest(path=path):
                moved = path.rename(self.root / "moved")
                path.symlink_to(moved, target_is_directory=moved.is_dir())
                self.refused()
                path.unlink()
                moved.rename(path)
        os.link(self.copy, self.root / "alias")
        self.refused()

    def test_reject_html_in_the_link_label(self):
        entry = self.skill / "SKILL.md"
        entry.write_text(entry.read_text().replace("[working rules]", '[<img src="outside.png">]'))
        self.refused()

    def test_only_declared_paths_and_ordinary_files(self):
        self.copy.rename(self.root / "preserved")
        os.mkfifo(self.copy)
        self.refused()
        self.copy.rename(self.root / "fifo")
        entry = self.skill / "SKILL.md"
        entry.write_text(entry.read_text().replace(COPY.as_posix(), "../outside.md"))
        self.refused()
        self.assertFalse(self.copy.exists())


if __name__ == "__main__":
    unittest.main()
