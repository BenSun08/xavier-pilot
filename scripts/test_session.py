"""Rehearse the project handoff with new CLI processes and disposable originals."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from handoff import digest, verification
from test_analysis import CI, ISSUE, LocalCommand

SCRIPTS = Path(__file__).resolve().parent


class Session(LocalCommand):
    def test_route_matrix(self):
        # Each command runs in a separate process. Inspect both the archive and independent inputs.
        for create, code, target, originals in (
            (ISSUE, 0, "target.json", ["issue.json"]),
            (CI, 0, "target.json", ["run.json", "jobs.json"]),
            (("event", "pull_request", "pr.json", "--target", "pr-target.json",
              "--follow-up", "pr-follow-up.json"), 0, "pr-target.json", ["pr.json", "pr-follow-up.json"]),
            (("verify", "plan.json", "pending.json"), 1, "plan.json", ["pending.json"]),
            (("maintenance", "plan.json", "failed.json", "plan.json", "maintenance.json"), 0,
             "plan.json", ["plan.json", "failed.json", "maintenance.json"]),
            (("compare", "trials.json"), 0, "trials.json", []),
        ):
            with self.subTest(command=create):
                saved = self.cli(*create, code=code)
                self.save("archive.json", saved)
                self.assertEqual(self.cli("validate", "archive.json"), saved)
                self.assertIn("Historical record only", self.cli("render", "archive.json"))
                resume = ("resume", "archive.json", "--target", target)
                self.cli(*resume, code=2)
                replay = (*resume, "--read-only")
                if originals:
                    self.assertIn("Historical evidence only", self.cli(*replay))
                    replay += ("--evidence", *originals)
                self.assertEqual(self.cli(*replay), self.cli(*create, "--brief", code=code))
                self.assertEqual(saved["decisions"], [])

    def test_change_only_one_fact(self):
        pr = ("event", "pull_request", "pr.json", "--target", "pr-target.json",
              "--follow-up", "pr-follow-up.json")
        for create, code, target, originals, name, path, value in (
            (ISSUE, 0, "target.json", ["issue.json"], "issue.json", ("comments", 0, "body"), "Updated"),
            (CI, 0, "target.json", ["run.json", "jobs.json"], "target.json", ("attempt",), 3),
            (pr, 0, "pr-target.json", ["pr.json", "pr-follow-up.json"], "pr-target.json", ("base",), "c"*40),
            (("verify", "plan.json", "pending.json"), 1, "plan.json", ["pending.json"],
             "pending.json", ("checks", 0, "observation"), "Different report, same label"),
        ):
            with self.subTest(path=path):
                saved = self.cli(*create, code=code)
                self.save("archive.json", saved)
                changed = self.read(name)
                field = changed
                for key in path[:-1]:
                    field = field[key]
                field[path[-1]] = value
                self.save("changed.json", changed)
                args = [target, "--evidence", *originals]
                args[args.index(name)] = "changed.json"
                output = self.cli("resume", "archive.json", "--read-only", "--target", *args, code=1)
                self.assertIn("STALE", output)
                self.assertNotIn("PASS", output)
                self.assertEqual(self.cli("validate", "archive.json"), saved)

    def test_rebuild_legacy_from_originals_and_reinspect_build(self):
        old = verification(self.read("plan.json"), self.read("pending.json"), legacy=True)
        self.save("legacy.json", old)
        args = ("--target", "plan.json", "--read-only", "--evidence", "pending.json")
        self.assertIn("Historical", self.cli("render", "legacy.json"))
        self.assertIn("STALE", self.cli("resume", "legacy.json", *args, code=1))
        fresh = self.cli("verify", "plan.json", "pending.json", code=1)
        self.assertNotEqual(old["result_id"], fresh["result_id"])
        self.assertIn(fresh["result_id"], (self.root / "project-handoff.md").read_text())
        self.save("fresh.json", fresh)
        self.assertIn("startup (windows) NOT_VERIFIED", self.cli("resume", "fresh.json", *args))
        self.assertEqual(self.read("legacy.json"), old)

        passed = self.cli("verify", "plan.json", "reported.json")
        self.save("positive.json", passed)
        replay = ("resume", "positive.json", "--target", "plan.json", "--read-only",
                  "--evidence", "reported.json")
        for build, expected in (("build-A", "PASS"), ("build-B", "BLOCKED")):
            builds = self.read("builds.json")
            builds["artifacts"]["startup"] = build
            self.save("now.json", builds)
            self.assertIn("verification PASS", self.cli(*replay))
            proc = subprocess.run([sys.executable, "-B", SCRIPTS / "current.py", "plan.json", "reported.json",
                                   "now.json", "attempts.json"], cwd=self.root, capture_output=True, text=True)
            self.assertEqual(proc.returncode, int(build == "build-B"), proc.stderr)
            self.assertEqual(json.loads(proc.stdout)["status"], expected)

    def test_task_ids_do_not_establish_meaning_or_authority(self):
        original = self.cli("verify", "plan.json", "pending.json", code=1)
        self.save("archive.json", original)
        for field, replacement in (("id", "launch"), ("expected", "Show a splash screen only")):
            with self.subTest(field=field):
                plan = self.read("plan.json")
                plan["criteria"][1][field] = replacement
                self.save("revised.json", plan)
                output = self.cli("resume", "archive.json", "--read-only", "--target", "revised.json",
                                  "--evidence", "pending.json", code=1)
                self.assertIn("STALE", output)
        # A project owner can establish equivalence. Neither a mapping nor replay supplies authority.
        self.assertEqual(original["decisions"], [])
        self.assertIn("No authority transfers", self.cli("render", "archive.json"))

    def test_dirty_project_in_a_fresh_process(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp).resolve()
            env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
            env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_OPTIONAL_LOCKS="0")

            def git(*args):
                return subprocess.check_output(["git", "-c", "core.hooksPath=" + os.devnull, *args],
                                               cwd=project, env=env, text=True)

            git("init", "-q")
            spec, note = project / "spec.md", project / "idea.md"
            spec.write_text("Base")
            git("add", "spec.md")
            git("-c", "user.name=Demo", "-c", "user.email=demo@example.invalid", "commit", "-qm", "Base")
            spec.write_text("Staged")
            git("add", "spec.md")
            spec.write_text("Working")
            note.write_text("Untracked")
            head = git("rev-parse", "HEAD").strip()

            def snapshot():
                # Only these two synthetic files are in scope. A name alone misses content edits.
                return digest([git("ls-files", "--stage"), spec.read_bytes().hex(), note.read_bytes().hex()])

            def observe(stamp):
                self.save("now.json", dict(self.read("target.json"), revision=head,
                                           changes=["spec.md", "idea.md"], snapshot=stamp))

            def replay(expected):
                before = {p: p.read_bytes() for p in project.rglob("*") if p.is_file()}
                proc = subprocess.run([sys.executable, "-B", SCRIPTS / "pilot.py", "resume",
                                       self.root / "archive.json", "--read-only", "--target", self.root / "now.json",
                                       "--evidence", self.root / "issue.json"], cwd=project, env=env,
                                      capture_output=True, text=True)
                self.assertEqual(proc.returncode, int(expected == "STALE"), proc.stderr)
                self.assertIn(expected, proc.stdout)
                self.assertEqual(before, {p: p.read_bytes() for p in project.rglob("*") if p.is_file()})

            original = snapshot()
            observe(original)
            self.save("archive.json", self.cli(*ISSUE[:-1], "now.json"))
            replay("Issue #9")
            for change in ("staged", "working", "untracked"):
                with self.subTest(change=change):
                    if change == "staged":
                        spec.write_text("Revised index")
                        git("add", "spec.md")
                        spec.write_text("Working")
                    elif change == "working":
                        spec.write_text("Edited")
                    else:
                        note.write_text("Edited note")
                    self.assertEqual(git("rev-parse", "HEAD").strip(), head)
                    # A caller reusing the old target can reconstruct history despite these edits.
                    replay("Issue #9")
                    self.assertNotEqual(snapshot(), original)
                    observe(snapshot())
                    replay("STALE")
                    spec.write_text("Staged")
                    git("add", "spec.md")
                    spec.write_text("Working")
                    note.write_text("Untracked")
                    self.assertEqual(snapshot(), original)
                    observe(original)


if __name__ == "__main__":
    unittest.main()
