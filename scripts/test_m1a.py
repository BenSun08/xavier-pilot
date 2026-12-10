import shutil
import tempfile
import unittest
from pathlib import Path

from check_m1a import check, DOMAIN, PACKAGE


class Package(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.domain = shutil.copytree(DOMAIN, self.root / "domain")
        self.skill = self.domain / PACKAGE
        self.entry = self.skill / "SKILL.md"
        self.ref = self.skill / "references/recovery.md"
        check(self.domain)

    def reject(self, reason):
        with self.assertRaisesRegex(ValueError, reason):
            check(self.domain)

    def test_identity(self):
        self.entry.write_text(self.entry.read_text().replace("name: xavier", "name: wrong"))
        self.reject("metadata")

    def test_copy(self):
        self.ref.write_text("different")
        self.reject("drift")
        self.ref.unlink()
        self.reject("missing")

    def test_links(self):
        original = self.entry.read_text()
        for path, reason in [("missing.md", "broken"), ("../../README.md", "escape"),
                             ("%2e%2e/out", "unsupported"), ("/etc/hosts", "escape")]:
            self.entry.write_text(original + f"\n[bad]({path})\n")
            self.reject(reason)

    def test_extra(self):
        (self.skill / "extra.md").touch()
        self.reject("extra")

    def test_case(self):
        self.entry.rename(self.skill / "skill.MD")
        self.reject("missing|extra")

    def test_linked_directory(self):
        saved = self.skill.rename(self.root / "backup")
        self.skill.symlink_to(saved, target_is_directory=True)
        self.reject("symlink")

    def test_restore(self):
        dest = self.root / "discovery" / self.skill.name
        dest.mkdir(parents=True)
        (dest / "old").write_bytes(b"prior local copy")
        saved = dest.rename(self.root / "saved")
        shutil.copytree(self.skill, dest)
        self.assertEqual({p.relative_to(dest): p.read_bytes() for p in dest.rglob("*") if p.is_file()},
                         {p.relative_to(self.skill): p.read_bytes() for p in self.skill.rglob("*") if p.is_file()})
        dest.rename(self.root / "aside")
        saved.rename(dest)
        self.assertEqual(list(dest.iterdir()), [dest / "old"])
        self.assertEqual((dest / "old").read_bytes(), b"prior local copy")


if __name__ == "__main__":
    unittest.main()
