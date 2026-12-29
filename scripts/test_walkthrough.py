"""Check the teaching material and its source, without grading or recording a learner."""
from hashlib import sha256
from pathlib import Path
import re
import shutil
import tempfile
import unittest

from check_m1a import DOMAIN, links, regular
from test_csv_exercise import EXERCISE
from test_csv_rehearsal import Orchard
from test_debugging import BAD, GOOD
from test_project_entry import PREVIEW, PROJECT
from verifier_copy import COPY, check

ROOT = DOMAIN.parent
GUIDE = DOMAIN / "playbook/learn.md"
REVISION = "144c66f7cde76cb14e98dcadd1fdfe7515c202364e1dfc4619097ea390b5eed0"
# Independently declared inputs. Never open a path taken from the guide.
SOURCES = ("demo/importer.py", "orchard/spec.md", "orchard/plan.md", "orchard/preview.py",
           "orchard/check_preview.py", "orchard/check_order.py", "essential/loader.patch",
           "essential/check_import.py", "scripts/test_project_entry.py", "scripts/test_debugging.py",
           "target.json", "run.json", "jobs.json")


def pins():
    guide = regular(DOMAIN, GUIDE).decode("utf-8")
    rows = re.findall(r"^\| ([^|\n]+) \| `([a-f0-9]{64})` \|$", guide, re.MULTILINE)
    if [name for name, _ in rows] != [*SOURCES, "preview B"]:
        raise ValueError("incomplete or conflicting reading inputs")
    return dict(rows)


def changed(expected, current):
    return {name for name in expected
            if name not in current or sha256(current[name]).hexdigest() != expected[name]}


def stale_readings(expected, files):
    # Identify changed originals before trying to derive B from the caller.
    stale = changed({name: expected[name] for name in SOURCES}, files)
    if stale:
        return stale
    preview = files["orchard/preview.py"]
    if preview.count(GOOD) != 1 or sha256(preview.replace(GOOD, BAD)).hexdigest() != expected["preview B"]:
        return {"preview B"}
    return set()


class Reading(unittest.TestCase):
    def test_exact_sources_and_changed_working_copy(self):
        self.assertIn(REVISION, regular(DOMAIN, GUIDE).decode("utf-8"))
        files = {}
        for name in SOURCES:
            base = ROOT if name.startswith("scripts/") else DOMAIN / "examples"
            files[name] = regular(ROOT, base / name)
        expected = pins()
        self.assertEqual(stale_readings(expected, files), set(), "STALE reading inputs")
        wrong_variant = {**expected, "preview B": expected["orchard/preview.py"]}
        self.assertEqual(stale_readings(wrong_variant, files), {"preview B"})
        files["orchard/preview.py"] = files["orchard/preview.py"].replace(GOOD, BAD)
        self.assertEqual(stale_readings(expected, files), {"orchard/preview.py"})
        del files["jobs.json"]
        self.assertEqual(stale_readings(expected, files), {"orchard/preview.py", "jobs.json"})

    def test_exercise_can_be_given_alone(self):
        self.assertEqual(links(DOMAIN, PROJECT / "exercise.md"), [])
        pages = []
        for name in ("exercise.md", "hints.md", "explanation.md"):
            content = regular(DOMAIN, PROJECT / name).decode("utf-8")
            self.assertIn(REVISION[:7], content)
            sections = re.split(r"^## (.+)$", content, flags=re.MULTILINE)
            self.assertEqual(sections[1::2], ["Follow an input", "Diagnose a change"])
            pages.append(sections[2::2])
        for question, hints, answer in zip(*pages):
            self.assertEqual(re.findall(r"^\*\*(L\d) · ", question, re.MULTILINE),
                             ["L1", "L2", "L3", "L4"])
            self.assertIn("pause", question.split("**L2")[0])
            self.assertEqual(re.findall(r"<details>\s*<summary>Hint (\d)", hints), ["1", "2"])
            self.assertEqual(hints.count("</details>"), 2)
            self.assertIn("**Feedback example.", answer)
            self.assertNotIn("**Feedback example.", question)

    def test_private_note_is_outside_the_copy(self):
        name = "xavier-walkthrough"
        self.assertEqual(check(name=name), "unchanged")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            note = root / "synthetic-progress.md"
            note.write_bytes(b"synthetic private marker")
            copy = shutil.copytree(DOMAIN / "skills" / name, root / name, symlinks=True)
            self.assertEqual(check(name=name, isolated=copy), "unchanged")
            self.assertEqual({p.relative_to(copy) for p in copy.rglob("*")},
                             {Path("SKILL.md"), COPY.parent, COPY})
            for file in (copy / "SKILL.md", copy / COPY):
                self.assertNotIn(note.read_bytes(), file.read_bytes())
            # A misplaced synthetic record invalidates this disposable copy.
            stray = shutil.copyfile(note, copy / COPY.parent / note.name)
            with self.assertRaisesRegex(ValueError, "extra or misnamed reference") as rejected:
                check(name=name, isolated=copy)
            self.assertNotIn("synthetic", str(rejected.exception))
            self.assertEqual(stray.read_bytes(), b"synthetic private marker")
            self.assertEqual(note.read_bytes(), stray.read_bytes())


class ParserVersion(Orchard):
    def test_recheck_the_explanation_after_a_parser_change(self):
        self.prepare(*PREVIEW, PROJECT / "check_order.py", EXERCISE / "check_import.py")
        self.add_local_work()
        base = self.git("rev-parse", "HEAD")
        index = self.git("ls-files", "--stage")
        key = "demo/importer.py"
        original = {key: pins()[key]}
        for patched in (False, True):
            if patched:
                self.apply_example()
            with self.subTest(patched=patched):
                before = self.snapshot()
                self.assertEqual(self.git("rev-parse", "HEAD"), base)
                self.assertEqual(self.git("ls-files", "--stage"), index)
                data = self.loader.read_bytes()
                self.assertEqual(changed(original, {key: data}), {key} if patched else set())
                if patched:
                    handoff = regular(DOMAIN, EXERCISE / "handoff.md").decode("utf-8")
                    self.assertIn(f"| A | `{sha256(data).hexdigest()}` |", handoff)
                    self.success(5, "check_import.py", "Duplicates")
                for source, output in (("id,id\n7,2\n", '["2"]\n'), ("id,id\n", "[]\n")):
                    run = self.python("preview.py", stdin=source)
                    expected = (1, "", "duplicate column\n") if patched else (0, output, "")
                    self.assertEqual((run.returncode, run.stdout, run.stderr), expected)
                self.success(2, "test_importer.py")
                self.success(3, "check_import.py", "ValidRows")
                self.success(2, "check_preview.py")
                self.success(1, "check_order.py")
                self.print_failure()
                self.assertEqual(self.protected(), self.before)
                self.assertEqual(self.snapshot(), before)


if __name__ == "__main__":
    unittest.main()
