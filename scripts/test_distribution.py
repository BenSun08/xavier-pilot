"""Exercise the offline release in disposable roots only."""
import contextlib
from hashlib import sha256
import io
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from verifier_copy import COPY, DOMAIN, ROLE, ROLES, SOURCE, inspect, root_directory


def snapshot(root):
    return {p.relative_to(root): (p.lstat().st_ino, p.lstat().st_mtime_ns,
                                  p.read_bytes() if not p.is_symlink() and p.is_file() else None)
            for p in root.rglob("*")}


class Distribution(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.lab = Path(tmp.name).resolve()
        self.user, self.project, self.vault = [self.lab / k for k in ("user", "project", "vault")]
        for path in self.user, self.project, self.vault:
            path.mkdir()

    def run_cli(self, *args, code=0):
        import distribution
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            actual = distribution.main([str(self.lab), *args])
        self.assertEqual(code, actual, stream.getvalue())
        return stream.getvalue()

    def predecessor(self, name):
        import distribution
        path = shutil.copytree(DOMAIN / "skills" / name, self.user / name)
        shared = (path / COPY).read_bytes()
        old = shared[:shared.index(b"## Identify the selected")] + shared[shared.index(b"## Check the assignment"):]
        self.assertEqual(sha256(old).hexdigest(), distribution.PREVIOUS)
        (path / COPY).write_bytes(old)
        return path

    def test_upgrade_backup_and_restore(self):
        path = self.predecessor(ROLE)
        original = snapshot(path)
        selected = ("user", "Custom", ROLE)
        before = snapshot(self.lab)
        self.run_cli("copy", *selected, code=2)
        self.run_cli("copy", *selected, "--upgrade", code=2)
        self.run_cli("backup", *selected, "--preview")
        self.assertEqual(snapshot(self.lab), before)
        self.run_cli("backup", *selected)
        self.assertEqual(snapshot(path), original)
        self.run_cli("backup", *selected, code=2)
        self.run_cli("copy", *selected, "--upgrade")
        self.run_cli("check", *selected)
        self.assertEqual((path / COPY).read_bytes(), (DOMAIN / SOURCE).read_bytes())
        before = snapshot(self.lab)
        self.run_cli("restore", *selected, "--preview")
        self.assertEqual(snapshot(self.lab), before)
        self.run_cli("restore", *selected)
        self.assertEqual(snapshot(path), original)
        self.run_cli("check", *selected, code=1)
        self.run_cli("restore", *selected, code=2)

    def test_restore_preserves_mode_change_even_if_bytes_match(self):
        path = self.predecessor(ROLE)
        selected = ("user", "Custom", ROLE)
        self.run_cli("backup", *selected)
        self.run_cli("copy", *selected, "--upgrade")
        (path / "SKILL.md").chmod(0o400)
        before = snapshot(self.lab)
        self.run_cli("restore", *selected, code=2)
        self.assertEqual(snapshot(self.lab), before)
        self.assertEqual((path / "SKILL.md").stat().st_mode & 0o777, 0o400)

    def test_wrong_case_in_source_path(self):
        source = self.vault / "domain"
        shutil.copytree(DOMAIN / "skills" / ROLE, source / "skills" / ROLE)
        (source / SOURCE).parent.mkdir()
        (source / SOURCE).write_bytes((DOMAIN / SOURCE).read_bytes())
        with patch("distribution.DOMAIN", source):
            for original in (source / "skills", source / "references", source):
                wrong = original.rename(original.with_name(original.name.upper()))
                before = snapshot(self.lab)
                self.run_cli("copy", "user", "Custom", ROLE, code=2)
                self.assertEqual(snapshot(self.lab), before)
                wrong.rename(original)

    def test_altered_release_and_linked_lab(self):
        source = self.vault / "domain"
        shutil.copytree(DOMAIN / "skills" / ROLE, source / "skills" / ROLE)
        (source / SOURCE).parent.mkdir()
        (source / SOURCE).write_bytes((DOMAIN / SOURCE).read_bytes())
        with patch("distribution.DOMAIN", source):
            self.run_cli("copy", "user", "Custom", ROLE, "--preview")
            for path in (source / SOURCE, source / "skills" / ROLE / COPY):
                path.write_bytes(path.read_bytes() + b"invalid")
            self.run_cli("copy", "user", "Custom", ROLE, code=2)
        self.user.rename(self.vault / "elsewhere")
        self.user.symlink_to(self.vault / "elsewhere")
        before = snapshot(self.lab)
        self.run_cli("copy", "user", "Custom", ROLE, code=2)
        self.assertEqual(snapshot(self.lab), before)

    def test_standalone_release(self):
        for name in ROLES:
            with self.subTest(name=name):
                ref = (DOMAIN / "skills" / name / COPY).read_bytes()
                self.assertIn(b"0.1.0", ref)
                self.assertIn(b"working/v1", ref)
                self.assertEqual(ref, (DOMAIN / SOURCE).read_bytes())

    def test_exact_presets_preview_check_and_repeat(self):
        essential = {"xavier-" + k for k in ("pilot", "discovery", "planning", "implementation",
                                            "feature-verification", "review")}
        learning = essential | {"xavier-onboarding", "xavier-walkthrough"}
        advanced = learning | {"xavier-" + k for k in ("impact", "eval", "arena", "interrogate")}
        complete = advanced | {"xavier-" + k for k in ("project-readiness", "debugging",
                                                      "delivery", "retrospective")}
        for preset, expected in (("Essential", essential), ("Learning", learning),
                                 ("Advanced", advanced), ("Complete", complete)):
            before = snapshot(self.lab)
            preview = self.run_cli("copy", "user", preset, "--preview")
            self.assertEqual(before, snapshot(self.lab))
            self.assertEqual(len(preview.splitlines()), len(expected))
            for name in expected:
                self.assertIn(str(self.user / name) + " ", preview)
            self.run_cli("check", "user", preset, code=1)
            self.run_cli("copy", "user", preset)
            self.assertEqual({p.name for p in self.user.iterdir()}, expected)
            stable = snapshot(self.lab)
            self.run_cli("check", "user", preset)
            self.run_cli("copy", "user", preset)
            self.assertEqual(snapshot(self.lab), stable)
        self.assertFalse(list(self.vault.iterdir()))

    def test_custom_in_isolation(self):
        for name in ROLES:
            self.run_cli("copy", "project", "Custom", name)
            self.assertEqual(list(self.project.iterdir()), [self.project / name])
            with root_directory(self.project / name) as fd:
                # Portable link and metadata check with no other roles or checkout inputs.
                self.assertEqual(inspect(fd, name, (self.project / name / COPY).read_bytes()), "unchanged")
            (self.project / name).rename(self.vault / name)
        self.run_cli("copy", "user", "Custom", ROLE, "xavier-arena")
        self.assertEqual({p.name for p in self.user.iterdir()}, {ROLE, "xavier-arena"})

    def test_invalid_selection_and_duplicate_roots(self):
        for selection in [("Custom",), ("Custom", ROLE, ROLE), ("Custom", "xavier-engineering"),
                          ("Custom", "../outside"), ("Learning", ROLE), ("custom", ROLE)]:
            self.run_cli("copy", "user", *selection, code=2)
        other = self.project / ROLE
        shutil.copytree(DOMAIN / "skills" / ROLE, other)
        before = snapshot(self.lab)
        self.run_cli("copy", "user", "Complete", code=2)
        self.assertEqual(before, snapshot(self.lab))
        other.rename(self.project / "alias")
        self.run_cli("copy", "user", "Complete", code=2)
        self.assertFalse(list(self.user.iterdir()))

    def test_ambiguous_neighbor_never_masks_a_duplicate(self):
        path = self.project / "sample"
        path.mkdir()
        for header in ('name: sample\ndescription: "safe"\rname: xavier-pilot',
                       'name: sample\ndescription: "safe"\u2028name: xavier-pilot',
                       'name: sample\n"name": xavier-pilot', 'name: sample\nname: "xavier-pilot"',
                       'name: sample\nNAME: xavier-pilot',
                       '"name": xavier-pilot\ndescription: "alias"\nmetadata:\n  name: other'):
            (path / "SKILL.md").write_text("---\n" + header + "\n---\n")
            before = snapshot(self.lab)
            self.run_cli("copy", "user", "Essential", "--preview", code=2)
            self.run_cli("copy", "user", "Essential", code=2)
            self.run_cli("check", "user", "Essential", code=2)
            self.assertEqual(before, snapshot(self.lab))

    def test_modified_last_role_blocks_entire_copy(self):
        role = self.user / ROLES[-1]
        for kind in ("local", "extra", "case", "link", "hardlink", "fifo", "missing"):
            with self.subTest(kind=kind):
                shutil.copytree(DOMAIN / "skills" / role.name, role)
                path = role / COPY
                if kind == "local":
                    (role / "SKILL.md").write_bytes((role / "SKILL.md").read_bytes() + b"secret-marker")
                elif kind == "extra":
                    (role / "undeclared").touch()
                elif kind == "case":
                    role.rename(self.user / role.name.upper())
                elif kind == "link":
                    path.unlink()
                    path.symlink_to(DOMAIN / SOURCE)
                elif kind == "hardlink":
                    os.link(path, self.vault / kind)
                elif kind == "fifo":
                    path.unlink()
                    os.mkfifo(path)
                else:
                    path.unlink()
                before = snapshot(self.lab)
                result = self.run_cli("copy", "user", "Complete", "--upgrade", code=2)
                self.assertNotIn("secret-marker", result)
                self.assertEqual(snapshot(self.lab), before)
                next(self.user.iterdir()).rename(self.vault / ("case-" + kind))


if __name__ == "__main__":
    unittest.main()
