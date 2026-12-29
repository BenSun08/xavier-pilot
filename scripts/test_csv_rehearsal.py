"""End-to-end Essential practice. Only the operator's disposable copies are changed."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from check_m1a import DOMAIN, regular
from evidence import digest, template
from test_csv_exercise import DEMO, EXERCISE

PILOT = Path(__file__).resolve().with_name("pilot.py")
PRINT_TEST = """import unittest

class PrintTest(unittest.TestCase):
    def test_print(self):
        self.fail("existing print failure")

if __name__ == "__main__":
    unittest.main()
"""


def intended_failure(run):
    log = run.stderr
    return (run.returncode == 1 and "Ran 2 tests" in log and "FAILED (failures=2)" in log
            and "FAIL: test_populated " in log and "FAIL: test_header_only " in log
            and log.count("AssertionError: ValueError not raised") == 2)


class Orchard(unittest.TestCase):
    """Common disposable baseline for the CSV and project-entry exercises."""

    def prepare(self, *extra):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.project = self.root / "project"
        self.project.mkdir()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_OPTIONAL_LOCKS="0")
        self.loader = self.project / "importer.py"
        for name in ("importer.py", "test_importer.py"):
            (self.project / name).write_bytes(regular(DOMAIN, DEMO / name))
        for source in extra:
            (self.project / source.name).write_bytes(regular(DOMAIN, source))
        (self.project / "test_print.py").write_text(PRINT_TEST)
        note = self.project / "note.md"
        note.write_bytes(b"base\n")
        self.git("init", "-q")
        self.git("add", "--", "importer.py", "test_importer.py", "test_print.py", "note.md",
                 *(p.name for p in extra))
        self.git("commit", "-qm", "Original importer")

    def add_local_work(self):
        note = self.project / "note.md"
        note.write_bytes(b"staged\n")
        self.git("add", "--", "note.md")
        note.write_bytes(b"working\n")
        (self.project / "idea.md").write_bytes(b"untracked\n")
        self.before = self.protected()

    def git(self, *args, patch=None):
        return subprocess.check_output(
            ["git", "-c", "core.hooksPath=" + os.devnull, "-c", "user.name=Orchard",
             "-c", "user.email=operator@example.invalid", *args],
            cwd=self.project, env=self.env, text=True, input=patch,
        )

    def protected(self):
        paths = ("test_print.py", "test_importer.py", "note.md", "idea.md")
        return (self.git("ls-files", "--stage", "--", *paths),
                [(self.project / name).read_bytes() for name in paths])

    def snapshot(self):
        return (self.git("rev-parse", "HEAD"), self.git("ls-files", "--stage"),
                self.git("status", "--porcelain", "--untracked-files=all"),
                {p.name: p.read_bytes() for p in self.project.iterdir() if p.name != ".git"})

    def python(self, *args, cwd=None, stdin=None):
        return subprocess.run([sys.executable, "-E", "-s", "-B", *args], cwd=cwd or self.project,
                              input=stdin, capture_output=True, text=True, env=self.env)

    def success(self, count, *args):
        run = self.python(*args, "-v")
        self.assertEqual(run.returncode, 0, run.stderr)
        unit = "test" if count == 1 else "tests"
        self.assertIn(f"Ran {count} {unit} in ", run.stderr)
        self.assertTrue(run.stderr.rstrip().endswith("\nOK"), run.stderr)
        return run.stderr

    def print_failure(self):
        run = self.python("test_print.py")
        self.assertEqual(run.returncode, 1, run.stderr)
        self.assertIn("FAIL: test_print ", run.stderr)
        self.assertIn("AssertionError: existing print failure", run.stderr)
        self.assertIn("FAILED (failures=1)", run.stderr)
        self.assertFalse(intended_failure(run))

    def apply_example(self):
        patch = regular(DOMAIN, EXERCISE / "loader.patch").decode("utf-8")
        self.git("apply", "--check", "--include=importer.py", "-", patch=patch)
        self.git("apply", "--include=importer.py", "-", patch=patch)


class Rehearsal(Orchard):
    def setUp(self):
        self.prepare()
        self.add_local_work()
        (self.project / "check_import.py").write_bytes(regular(DOMAIN, EXERCISE / "check_import.py"))

    def check_loader(self):
        duplicates = self.success(5, "check_import.py", "Duplicates")
        valid = self.success(3, "check_import.py", "ValidRows")
        original = self.success(2, "test_importer.py")
        self.print_failure()
        self.assertEqual(self.protected(), self.before)
        return duplicates, valid + original

    def test_red_then_green_and_scoped_commit(self):
        self.success(2, "test_importer.py")
        self.print_failure()
        self.success(3, "check_import.py", "ValidRows")
        missing = self.python("unavailable_runner.py")
        self.assertEqual(missing.returncode, 2)
        self.assertFalse(intended_failure(missing))
        red = self.python("check_import.py", "Duplicates.test_populated", "Duplicates.test_header_only")
        self.assertTrue(intended_failure(red), red.stderr)
        self.apply_example()
        self.check_loader()

        scope = ("importer.py", "check_import.py")
        self.git("add", "--", *scope)
        self.git("diff", "--cached", "--check", "--", *scope)
        for name in scope:
            self.assertEqual(self.git("show", ":" + name), (self.project / name).read_text(encoding="utf-8"))
        self.git("commit", "--only", "-qm", "Reject repeated CSV names before mapping", "--", *scope)
        self.assertEqual(set(self.git("diff-tree", "--no-commit-id", "--name-only", "-r", "HEAD").splitlines()),
                         set(scope))
        self.assertEqual(self.git("status", "--porcelain"), "MM note.md\n?? idea.md\n")
        self.assertEqual(self.git("show", "HEAD:note.md"), "base\n")
        self.assertEqual(self.protected(), self.before)

    def trace_ui(self, label):
        # The operator supplies a separate caller. Leave WP1 and its commit untouched.
        view = self.root / ("view-" + label)
        view.mkdir()
        (view / "importer.py").write_bytes(self.loader.read_bytes())
        (view / "simulate_ui.py").write_bytes(regular(DOMAIN, EXERCISE / "simulate_ui.py"))
        run = self.python("simulate_ui.py", cwd=view)
        self.assertEqual(run.returncode, 0, run.stderr)
        result = json.loads(run.stdout)
        self.assertEqual(result["normal"], dict(rows=[{"id": i} for i in ("7", "2", "5")], error="", open=True))
        self.assertEqual(result["before"], [{"id": "old"}])
        self.assertEqual(result["handler"], dict(rows=result["before"], error="duplicate column", open=True))
        # Our exercise must expose the high-severity combined defect.
        self.assertEqual(result["combined"], dict(rows=[], error="duplicate column", open=True))

    def plan(self):
        # Bind live staged and working bytes, including the two untracked files.
        changes = sorted(line[3:] for line in self.git("status", "--porcelain").splitlines())
        self.assertEqual(changes, ["check_import.py", "idea.md", "importer.py", "note.md"])
        contents = {name: (self.project / name).read_bytes().hex() for name in changes}
        return dict(repository="orchard/import", revision=self.git("rev-parse", "HEAD").strip(),
                    changes=changes, snapshot=digest([self.git("ls-files", "--stage"), contents]),
                    synthetic=True, criteria=[
                        dict(id="AC1", environment=sys.platform, expected="Reject equal headers before mapping"),
                        dict(id="AC2", environment=sys.platform, expected="Keep valid records in input order"),
                        dict(id="AC3", environment="windows", expected="Show error, keep data and stay open"),
                    ])

    def cli(self, *args, code=0):
        run = self.python(PILOT, *args, cwd=self.root)
        self.assertEqual(run.returncode, code, run.stderr + run.stdout)
        return run.stdout

    def archive(self, label):
        plan = self.plan()
        report = template(plan)
        for row, log, observation in zip(report["checks"][:2], self.check_loader(),
                                         ("Five duplicate cases rejected", "Order and original controls passed")):
            log_name = label + "-" + row["id"] + ".log"
            (self.root / log_name).write_text(observation + "\n" + log, encoding="utf-8")
            row.update(result="PASS", method="Run disposable loader assertions", observation=observation,
                       source="direct", evidence=log_name + "#L1")
        plan_name, report_name = label + "-plan.json", label + "-report.json"
        (self.root / plan_name).write_text(json.dumps(plan))
        (self.root / report_name).write_text(json.dumps(report))
        record = self.cli("verify", plan_name, report_name, code=1)
        self.assertEqual(json.loads(record)["decisions"], [])
        (self.root / (label + ".json")).write_text(record)
        return plan

    def replay(self, label, code=0):
        return self.cli("resume", label + ".json", "--read-only", "--target", "now.json",
                        "--evidence", label + "-report.json", code=code)

    def check_current_replay(self, label):
        current = self.replay(label)
        # A historical rendering repeats the same rows. Require a current match
        # and compare whole lines so that #L100 cannot stand in for #L1.
        self.assertNotIn("Historical", current)
        self.assertIn("No authority transfers.", current)
        rows = [line for line in current.splitlines() if line.startswith(("AC", "Evidence · "))]
        self.assertEqual(rows, [
            "AC3 (windows) NOT_VERIFIED via none", "Evidence · report check AC3",
            f"AC1 ({sys.platform}) PASS via direct", f"Evidence · {label}-AC1.log#L1",
            f"AC2 ({sys.platform}) PASS via direct", f"Evidence · {label}-AC2.log#L1",
        ])

    def test_fresh_handoff_after_parser_change(self):
        self.apply_example()
        a = self.loader.read_bytes()
        first = self.archive("A")
        self.trace_ui("A")
        now = self.root / "now.json"
        now.write_text(json.dumps(self.plan()))
        before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        self.assertIn("Historical record only", self.cli("render", "A.json"))
        historical = self.cli("resume", "A.json", "--read-only", "--target", "now.json")
        self.assertIn("Historical evidence only", historical)
        self.check_current_replay("A")
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()})

        # Operator variants on this same base. Sorting violates both order checks.
        b = a.replace(b"return list(reader)", b'return sorted(reader, key=lambda row: row.get("id", ""))')
        self.loader.write_bytes(b)
        now.write_text(json.dumps(self.plan()))
        self.assertIn("STALE", self.replay("A", code=1))
        for test, name in (("check_import.py", "test_sequence"), ("test_importer.py", "test_order")):
            run = self.python(test)
            self.assertEqual(run.returncode, 1)
            self.assertIn(f"FAIL: {name} ", run.stderr)
            self.assertIn("AssertionError: Lists differ", run.stderr)
            self.assertIn("FAILED (failures=1)", run.stderr)
        self.print_failure()

        c = a.replace(b"names = reader.fieldnames\n    if names is not None and len(names)",
                      b"names = reader.fieldnames or []\n    if len(names)")
        self.loader.write_bytes(c)
        changed = self.plan()
        self.assertEqual(first["revision"], changed["revision"])
        self.assertNotEqual(first["snapshot"], changed["snapshot"])
        now.write_text(json.dumps(changed))
        self.assertIn("STALE", self.replay("A", code=1))
        self.archive("C")
        self.trace_ui("C")
        self.check_current_replay("C")
        self.assertEqual(self.protected(), self.before)

        handoff = regular(DOMAIN, EXERCISE / "handoff.md").decode("utf-8")
        pins = {"original": regular(DOMAIN, DEMO / "importer.py"), "A": a, "B": b, "C": c}
        for name in ("loader.patch", "check_import.py", "simulate_ui.py"):
            pins[name] = regular(DOMAIN, EXERCISE / name)
        for name, data in pins.items():
            self.assertIn(f"| {name} | `{sha256(data).hexdigest()}` |", handoff)


if __name__ == "__main__":
    unittest.main()
