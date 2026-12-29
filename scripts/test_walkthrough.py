"""Check the teaching material and its source, without grading or recording a learner."""
from hashlib import sha256
import re
import unittest

from check_m1a import DOMAIN, links, regular
from test_debugging import BAD, GOOD
from test_project_entry import PROJECT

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


class Reading(unittest.TestCase):
    def test_exact_sources_and_changed_working_copy(self):
        self.assertIn(REVISION, regular(DOMAIN, GUIDE).decode("utf-8"))
        files = {}
        for name in SOURCES:
            base = ROOT if name.startswith("scripts/") else DOMAIN / "examples"
            files[name] = regular(ROOT, base / name)
        preview = files["orchard/preview.py"]
        self.assertEqual(preview.count(GOOD), 1)
        files["preview B"] = preview.replace(GOOD, BAD)
        expected = pins()
        self.assertEqual(changed(expected, files), set(), "STALE reading inputs")
        files["orchard/preview.py"] = files["preview B"]
        self.assertEqual(changed(expected, files), {"orchard/preview.py"})
        del files["jobs.json"]
        self.assertEqual(changed(expected, files), {"orchard/preview.py", "jobs.json"})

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


if __name__ == "__main__":
    unittest.main()
