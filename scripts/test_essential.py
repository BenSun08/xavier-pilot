"""Exercise repository copies and practice inputs. No host discovery or model calls."""
import csv
from hashlib import sha256
from pathlib import Path
import re
import shutil
import tempfile
import unittest

from check_m1a import links, regular
from verifier_copy import COPY, DOMAIN, ESSENTIAL, ROLES, check


def snapshot(root):
    return {p.relative_to(root): (p.read_bytes(), p.stat().st_mtime_ns)
            for p in root.rglob("*") if p.is_file()}


class Essential(unittest.TestCase):
    def test_declared_roles_only(self):
        self.assertEqual(ESSENTIAL, ("xavier-pilot", "xavier-discovery", "xavier-planning",
                                     "xavier-implementation", "xavier-feature-verification", "xavier-review"))
        self.assertEqual(ROLES, ESSENTIAL + ("xavier-project-readiness", "xavier-onboarding",
                                             "xavier-debugging", "xavier-walkthrough",
                                             "xavier-impact", "xavier-interrogate", "xavier-arena",
                                             "xavier-eval", "xavier-delivery", "xavier-retrospective"))
        for name in ("xavier-engineering", "Xavier-Pilot", "../xavier-pilot", "xavier-unlisted"):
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
                saved = (copy / COPY).rename(root / "saved.md")
                self.assertEqual(check(name=name, isolated=copy), "missing")
                self.assertFalse((copy / COPY).exists())
                (copy / COPY).write_text("local edit")
                with self.assertRaises(ValueError):
                    check(name=name, isolated=copy)
                self.assertEqual((copy / COPY).read_text(), "local edit")
                (copy / COPY).rename(root / "edit.md")
                saved.rename(copy / COPY)
                self.assertEqual(check(name=name, isolated=copy), "unchanged")
                self.assertEqual((root / "edit.md").read_text(), "local edit")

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

    def test_single_design_packet_without_git(self):
        examples = DOMAIN / "examples/essential"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            for name in ("review-brief.md", "proposal.md"):
                (root / name).write_bytes(regular(DOMAIN, examples / name))
            before = snapshot(root)
            brief, proposal = root / "review-brief.md", root / "proposal.md"
            self.assertEqual(links(root, brief), ["proposal.md"])
            self.assertEqual(links(root, proposal), [])
            pins = re.findall(r"^SHA-256 `([0-9a-f]{64})`$", brief.read_text(encoding="utf-8"), re.MULTILINE)
            original = proposal.read_bytes()
            self.assertEqual(pins, [sha256(original).hexdigest()])
            changed = original.replace(b"exactly equal", b"equal ignoring case")
            self.assertNotIn(sha256(changed).hexdigest(), pins)
            self.assertEqual(snapshot(root), before)
            self.assertEqual(set(root.iterdir()), {brief, proposal})

    def test_d1_omits_validation_for_an_empty_body(self):
        # Operator's model of draft D1. Never used as the implementation or its oracle.
        def trace(lines):
            records = csv.reader(lines)
            names = next(records)
            rows = []
            for record in records:
                if len(set(names)) != len(names):
                    raise ValueError("duplicate column")
                rows.append(dict(zip(names, record)))
            return rows

        self.assertEqual(trace(["id", "B", "A"]), [{"id": "B"}, {"id": "A"}])
        self.assertEqual(trace(["id"]), [])
        with self.assertRaisesRegex(ValueError, "duplicate column"):
            trace(["id,id", "7,2"])
        # AC1 requires an error even here. D1.2 is never reached.
        self.assertEqual(trace(["id,id"]), [])

    def test_csv_plan_coverage_in_both_directions(self):
        examples = DOMAIN / "examples/essential"
        brief = regular(DOMAIN, examples / "brief.md").decode("utf-8")
        criteria = set(re.findall(r"^- \*\*(R\d+) / (AC\d+)\.", brief, re.MULTILINE))
        self.assertEqual(criteria, {("R1", "AC1"), ("R2", "AC2"), ("R3", "AC3")})
        plan = regular(DOMAIN, examples / "plan.md").decode("utf-8")
        table = plan.split("## Trace the work\n\n", 1)[1].split("\n\n", 1)[0]
        rows = [tuple(field.strip() for field in line.split("|")[1:-1])
                for line in table.splitlines()[2:]]
        self.assertEqual([row[:4] for row in rows], [
            ("R2", "AC2", "T2", "WP1"), ("R1", "AC1", "T1", "WP1"), ("R3", "AC3", "T3", "WP2"),
        ])

        def gaps(proposals):
            covered = {(r, ac) for r, ac, task, package, check in proposals if check}
            unrelated = {task for r, ac, task, package, check in proposals if (r, ac) not in criteria}
            return criteria - covered, unrelated

        self.assertEqual(gaps(rows), (set(), set()))
        # The incomplete sketch drops the UI check and adds an unrelated color change.
        sketch = rows[:-1] + [("", "", "T4", "WP1", "Change the theme")]
        self.assertEqual(gaps(sketch), ({("R3", "AC3")}, {"T4"}))


if __name__ == "__main__":
    unittest.main()
