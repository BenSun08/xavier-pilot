"""Exercise repository copies and practice inputs. No host discovery or model calls."""
from pathlib import Path
import re
import shutil
import tempfile
import unittest

from check_m1a import links
from verifier_copy import COPY, DOMAIN, ROLES, check


def snapshot(root):
    return {p.relative_to(root): (p.read_bytes(), p.stat().st_mtime_ns)
            for p in root.rglob("*") if p.is_file()}


class Essential(unittest.TestCase):
    def test_declared_roles_only(self):
        self.assertEqual(ROLES, ("xavier-pilot", "xavier-discovery", "xavier-feature-verification"))
        for name in ("xavier-engineering", "Xavier-Pilot", "../xavier-pilot", "xavier-impact"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                with self.assertRaisesRegex(ValueError, "undeclared role"):
                    check(Path(tmp).resolve(), name=name, fill=True)
                self.assertFalse(list(Path(tmp).iterdir()))

    def test_one_role_at_a_time(self):
        for name in ROLES:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp).resolve()
                source = DOMAIN / "skills" / name
                self.assertEqual(check(name=name), "unchanged")
                copy = shutil.copytree(source, root / name, symlinks=True)
                before = snapshot(root)
                self.assertEqual(set(before), {Path(name) / "SKILL.md", Path(name) / COPY})
                self.assertEqual(check(name=name, isolated=copy), "unchanged")
                self.assertEqual(links(copy, copy / "SKILL.md"), [COPY.as_posix()])
                self.assertEqual(links(copy, copy / COPY), [])
                self.assertEqual(snapshot(root), before)

                # Neither an extra dependency nor a changed local rule may pass.
                extra = copy / "other.md"
                extra.write_text("unavailable sibling")
                with self.assertRaises(ValueError):
                    check(name=name, isolated=copy)
                extra.rename(root / "other.md")
                (copy / COPY).write_text("local edit")
                with self.assertRaises(ValueError):
                    check(name=name, isolated=copy)
                self.assertEqual((copy / COPY).read_text(), "local edit")

    def test_paired_selection_exercises(self):
        # Structural coverage only. Compare meaning and decisions manually in each language.
        guide = (DOMAIN / "playbook/essential.md").read_text(encoding="utf-8")
        rows = re.findall(r"^\| S(\d+)[^|]*\|([^|]+)\|([^|]+)\|([^|\n]+)\|$", guide, re.MULTILINE)
        self.assertEqual([int(r[0]) for r in rows], list(range(1, 15)))
        for case, en, zh, decision in rows:
            with self.subTest(case=case):
                self.assertRegex(en, r"[A-Za-z]")
                self.assertRegex(zh, r"[\u4e00-\u9fff]")
                self.assertEqual(re.findall(r"\$xavier[-a-z]*", en), re.findall(r"\$xavier[-a-z]*", zh))
                self.assertTrue(decision.strip())


if __name__ == "__main__":
    unittest.main()
