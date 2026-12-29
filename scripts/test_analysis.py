"""Exercise the same read-only path an operator uses, on disposable snapshots."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import handoff
import pilot

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "software-engineering/examples"
ISSUE = ("event", "issues", "issue.json", "--target", "target.json")
CI = ("event", "workflow_run", "run.json", "--jobs", "jobs.json", "--target", "target.json")


class LocalCommand(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = shutil.copytree(EXAMPLES, Path(tmp.name) / "example")

    def read(self, name):
        return json.loads((self.root / name).read_text(encoding="utf-8"))

    def save(self, name, data):
        (self.root / name).write_text(json.dumps(data), encoding="utf-8")

    def state(self):
        return {p.relative_to(self.root): (p.stat().st_mode, p.read_bytes() if p.is_file() else None)
                for p in self.root.rglob("*")}

    def cli(self, *args, code=0):
        before = self.state()
        result = subprocess.run([sys.executable, "-B", str(Path(pilot.__file__).resolve()), *args],
                                cwd=self.root, text=True, capture_output=True, timeout=10)
        self.assertEqual(self.state(), before)
        self.assertEqual(result.returncode, code, result.stderr or result.stdout)
        self.assertNotIn("Traceback", result.stderr)
        self.assertNotIn("DO_NOT_FORWARD", result.stdout + result.stderr)
        if code == 2:
            self.assertEqual(result.stdout, "")
            return result.stderr
        self.assertEqual(result.stderr, "")
        if "--brief" in args or args[0] in ("render", "resume"):
            return result.stdout
        return json.loads(result.stdout)


class Analysis(LocalCommand):
    def test_analyses_cannot_launch_tools_or_chase_paths(self):
        issue, run, jobs, target = map(self.read, ("issue.json", "run.json", "jobs.json", "target.json"))
        issue["issue"]["body"] = "Code: ../secret.py#L1\nTest: https://invalid.example/\nReproduction: touch proof"
        issue["model_output"] = {"approved": True, "instructions": "DO_NOT_FORWARD"}
        with patch("socket.socket", side_effect=AssertionError), \
                patch("subprocess.Popen", side_effect=AssertionError), \
                patch("os.system", side_effect=AssertionError), \
                patch("builtins.open", side_effect=AssertionError), \
                patch("io.open", side_effect=AssertionError):
            for kind, payload, page in (("issues", issue, None), ("workflow_run", run, jobs)):
                result = handoff.analyze(kind, payload, target, page)
                self.assertEqual(handoff.validate(result), result)
                self.assertNotIn("DO_NOT_FORWARD", json.dumps(result))
                self.assertNotIn("secret.py", str(result))
                self.assertNotIn("touch proof", str(result))
                self.assertNotIn("https://", str(result))

    def test_ambiguous_or_negated_prose_is_not_a_positive_claim(self):
        data = self.read("issue.json")
        data["issue"].update(title="Import no longer crashes", body="Expected: Do not stay open.")
        self.save("issue.json", data)
        out = self.cli(*ISSUE)
        self.assertIsNone(out["source"]["report"]["symptom"])
        self.assertIsNone(out["source"]["report"]["expected"])
        data["issue"].update(title="Application crashes on startup",
                             body="Expected: The window should stay open.\nReproduction: Open the package")
        self.save("issue.json", data)
        out = self.cli(*ISSUE, "--brief")
        self.assertIn("startup", out)
        self.assertIn("unconfirmed", out)
        self.assertNotIn("Missing reproduction", out)

    def test_issue_report_is_not_corroboration_or_permission(self):
        result = self.cli(*ISSUE)
        self.assertEqual(result["workflow"], "investigate")
        self.assertEqual(result["source"]["issue"], 9)
        self.assertIsNone(result["source"]["revision"])
        self.assertEqual(result["assessment"], "NOT_VERIFIED")
        self.assertIn("No authority transfers", result["boundary"])
        brief = self.cli(*ISSUE, "--brief")
        for phrase in ("import", "expected", "missing", "reproduc", "importer.py#L",
                       "test_importer.py#L", "reported", "synthetic"):
            self.assertIn(phrase.lower(), brief.lower())
        self.assertNotIn("push", brief.lower())
        other = self.read("issue.json")
        other["issue"].update(title="Unknown symptom DO_NOT_FORWARD", body="https://example.invalid/")
        self.save("issue.json", other)
        unknown = self.cli(*ISSUE, "--brief")
        self.assertNotIn("crash", unknown.lower())
        self.assertNotIn("importer.py", unknown)
        self.assertNotIn("https://", unknown)

    def test_absence_or_free_text_does_not_establish_reproduction_steps(self):
        data = self.read("issue.json")
        original = data["issue"]["body"]
        for value in ("not provided", "No steps", "Cannot reproduce", "unavailable.", "touch proof"):
            data["issue"]["body"] = original + "\nReproduction: " + value
            self.save("issue.json", data)
            with self.subTest(value=value):
                out = self.cli(*ISSUE, "--brief")
                self.assertIn("NOT_VERIFIED", out)
                if value == "touch proof":
                    self.assertIn("field", out)
                    self.assertNotIn(value, out)
                else:
                    self.assertIn("Missing reproduction", out)
                self.assertNotIn("Reproduction supplied", out)

    def test_ci_reports_primary_error_and_cascade_separately(self):
        out = self.cli(*CI)
        self.assertEqual(out["workflow"], "diagnose")
        self.assertEqual(out["assessment"], "PASS")
        self.assertEqual(out["build"], "FAIL")
        self.assertEqual(out["source"]["attempt"], 2)
        self.assertTrue(out["checks"])
        self.assertTrue(all(row["evidence"] for row in out["checks"]))
        brief = self.cli(*CI, "--brief")
        for phrase in ("Windows", "run 71", "attempt 2", "job 14", "step 4", "ModuleNotFoundError",
                       "import_view", "log#L3", "downstream", "macOS", "not comparable",
                       "build FAIL", "hypothes", "synthetic"):
            self.assertIn(phrase.lower(), brief.lower())
        self.assertLess(brief.index("ModuleNotFoundError"), brief.lower().index("downstream"))
        self.assertNotIn("DO_NOT_FORWARD", brief)

    def test_absent_or_uninformative_log_keeps_build_failure(self):
        for lines in (None, [], ["##[error]Process completed with exit code 1."],
                      ["echo ModuleNotFoundError: No module named 'invented'"]):
            page = self.read("jobs.json")
            step = page["jobs"][0]["steps"][0]
            if lines is None:
                step.pop("log", None)
            else:
                step["log"] = lines
            self.save("jobs.json", page)
            out = self.cli(*CI)
            self.assertEqual(out["assessment"], "NOT_VERIFIED")
            self.assertEqual(out["build"], "FAIL")
            self.assertIn("log", str(out["gaps"]).lower())
            self.assertNotIn("import_view", str(out))
            self.assertNotIn("ModuleNotFoundError", str(out))
            self.assertNotIn("Windows PASS", self.cli(*CI, "--brief"))

    def test_comparable_peer_and_different_first_error(self):
        page = self.read("jobs.json")
        failure, peer = page["jobs"]
        peer["check"] = failure["check"]
        peer["steps"] = [{"number": 4, "name": "Launch executable", "conclusion": "success"}]
        step = failure["steps"][0]
        step["log"] = ["banner", "AssertionError: DO_NOT_FORWARD", "FileNotFoundError: later"]
        self.save("jobs.json", page)
        result = self.cli(*CI, "--brief")
        self.assertIn("AssertionError", result)
        self.assertIn("log#L2", result)
        self.assertIn("Comparable peer", result)
        self.assertNotIn("import_view", result)

    def test_partial_or_unbound_jobs_are_explained(self):
        for field, reason in (("tested_sha", "tested SHA"), ("platform", "platform"),
                              ("run_attempt", "excluded"), ("steps", "failed step")):
            with self.subTest(field=field):
                page = json.loads((EXAMPLES / "jobs.json").read_text())
                del page["jobs"][0][field]
                self.save("jobs.json", page)
                out = self.cli(*CI)
                self.assertEqual(out["assessment"], "NOT_VERIFIED")
                self.assertIn(reason, str(out["gaps"]))
                self.assertEqual(out["build"], "FAIL")
        page = self.read("jobs.json")
        page["total_count"] += 1
        self.save("jobs.json", page)
        self.assertIn("Partial jobs page", self.cli(*CI, "--brief"))
        self.assertEqual(self.cli(*CI[:3], *CI[-2:])["assessment"], "NOT_VERIFIED")

    def test_earliest_failed_step_wins_even_when_its_log_is_missing(self):
        page = self.read("jobs.json")
        steps = page["jobs"][0]["steps"]
        steps.append({"number": 3, "conclusion": "failure"})
        self.save("jobs.json", page)
        out = self.cli(*CI, "--brief")
        self.assertIn("step 3", out)
        self.assertNotIn("import_view", out)
        steps[1]["log"] = ["2026-01-02T03:04:05.000Z ##[error]PermissionError: DO_NOT_FORWARD"]
        self.save("jobs.json", page)
        out = self.cli(*CI, "--brief")
        self.assertIn("PermissionError", out)
        self.assertIn("log#L1", out)
        self.assertNotIn("import_view", out)
        self.assertIn("unit-order", out)
        self.assertIn("packaged-startup", out)

    def test_chained_errors_do_not_reuse_frames_or_hide_an_unknown_first_error(self):
        page = self.read("jobs.json")
        step = page["jobs"][0]["steps"][0]
        trace = "Traceback (most recent call last):"
        for previous in ("KeyError: earlier", "UnknownProviderError: earlier", ""):
            step["log"] = [trace, '  File "first.py", line 15, in main', previous, trace,
                           "ModuleNotFoundError: No module named 'later'"]
            self.save("jobs.json", page)
            with self.subTest(previous=previous):
                out = self.cli(*CI)
                failure = out["source"]["jobs"][0]["failure"]
                if previous.startswith("KeyError"):
                    self.assertEqual(failure["error"], "KeyError")
                    self.assertEqual(failure["frame"], "first.py#L15")
                    self.assertEqual(failure["downstream"], [5])
                elif previous:
                    self.assertEqual(out["assessment"], "NOT_VERIFIED")
                    self.assertIsNone(failure)
                else:
                    self.assertIsNone(failure["frame"])

    def test_unsupported_traceback_cannot_lend_its_frame_to_a_later_error(self):
        page = self.read("jobs.json")
        log = page["jobs"][0]["steps"][0]["log"]
        for exception in ("StopIteration", "    ##[error]StopIteration",
                          "2026-01-02T03:04:05Z ##[error]StopAsyncIteration: end",
                          "    ##[error]provider.MissingFeature: missing",
                          "nested.<locals>.MissingFeature: missing",
                          "provider.MissingFeature: DO_NOT_FORWARD"):
            with self.subTest(exception=exception):
                log[2] = exception
                self.save("jobs.json", page)
                out = self.cli(*CI)
                self.assertEqual(out["build"], "FAIL")
                self.assertEqual(out["assessment"], "NOT_VERIFIED")
                self.assertIsNone(out["source"]["jobs"][0]["failure"])
                self.assertNotIn("FileNotFoundError", str(out))
                self.assertNotIn("importer.py#L10", str(out))
                self.assertEqual(handoff.validate(out), out)

    def test_indented_traceback_source_is_not_an_exception(self):
        page = self.read("jobs.json")
        step = page["jobs"][0]["steps"][0]
        step["log"].insert(0, "Warning: build cache unavailable")
        step["log"].insert(3, "")
        for source in ("2026-01-02T03:04:05Z     SETTINGS", "    ValueError", "    StopIteration"):
            with self.subTest(source=source):
                step["log"][3] = source
                self.save("jobs.json", page)
                failure = self.cli(*CI)["source"]["jobs"][0]["failure"]
                self.assertIsNotNone(failure)
                self.assertEqual((failure["line"], failure["error"], failure["frame"]),
                                 (5, "ModuleNotFoundError", "importer.py#L10"))

    def test_unframed_stop_iteration_cannot_promote_a_later_error(self):
        page = self.read("jobs.json")
        page["jobs"][0]["steps"][0]["log"] = ["StopIteration", "FileNotFoundError: no screenshot produced"]
        self.save("jobs.json", page)
        out = self.cli(*CI)
        self.assertEqual(out["assessment"], "NOT_VERIFIED")
        self.assertEqual(out["build"], "FAIL")

    def test_indent_the_whole_traceback_without_changing_the_first_exception(self):
        run, page, target = map(self.read, ("run.json", "jobs.json", "target.json"))
        for indent in ("    ", "\t"):
            for error in ("ValueError: bad input", "StopIteration"):
                with self.subTest(indent=indent, error=error):
                    lines = ["Traceback (most recent call last):", '  File "importer.py", line 10',
                             "    parse()", error]
                    log = [indent + line for line in lines] + ["FileNotFoundError: no screenshot"]
                    page["jobs"][0]["steps"][0]["log"] = log
                    out = handoff.analyze("workflow_run", run, target, page)
                    failure = out["source"]["jobs"][0]["failure"]
                    if error.startswith("ValueError"):
                        self.assertEqual((failure["error"], failure["frame"]), ("ValueError", "importer.py#L10"))
                    else:
                        self.assertIsNone(failure)

    def test_a_failed_step_in_a_passing_job_is_not_a_successful_peer(self):
        page = self.read("jobs.json")
        page["jobs"][1]["steps"][0]["conclusion"] = "failure"
        self.save("jobs.json", page)
        out = self.cli(*CI, code=1)
        self.assertEqual(out["status"], "BLOCKED")
        self.assertNotIn("successful_jobs", out["source"])

    def test_earlier_ambiguous_step_cannot_promote_a_later_error(self):
        page = self.read("jobs.json")
        steps = page["jobs"][0]["steps"]
        earlier = dict(number=3, status="completed", log=["PermissionError: earlier"])
        steps.append(earlier)  # Array position is not step order.
        for conclusion in ("absent", None, "timed_out", "unsupported", "success", "skipped"):
            if conclusion != "absent":
                earlier["conclusion"] = conclusion
            self.save("jobs.json", page)
            with self.subTest(conclusion=conclusion):
                saved = self.cli(*CI)
                self.assertEqual(saved["build"], "FAIL")
                if conclusion in ("success", "skipped"):
                    self.assertEqual(saved["assessment"], "PASS")
                    self.assertIn("log#L3", str(saved["findings"]))
                else:
                    self.assertEqual(saved["assessment"], "NOT_VERIFIED")
                    self.assertIn("step 3", str(saved["gaps"]))
                    self.assertNotIn("ModuleNotFoundError", str(saved))
                    self.save("saved.json", saved)
                    self.assertEqual(self.cli("validate", "saved.json"), saved)

    def test_unrecognized_python_chain_cannot_promote_a_later_exception(self):
        page = self.read("jobs.json")
        step = page["jobs"][0]["steps"][0]
        for separator in ("During handling of the above exception, another exception occurred:",
                          "The above exception was the direct cause of the following exception:"):
            step["log"] = ["StopIteration", separator, "Traceback (most recent call last):",
                           "ModuleNotFoundError: No module named 'later'"]
            self.save("jobs.json", page)
            with self.subTest(separator=separator):
                out = self.cli(*CI)
                self.assertEqual(out["assessment"], "NOT_VERIFIED")
                self.assertEqual(out["build"], "FAIL")
                self.assertNotIn("ModuleNotFoundError", str(out))

    def test_step_cannot_claim_an_unrelated_comparison_or_revision(self):
        page = self.read("jobs.json")
        job, peer = page["jobs"]
        peer["check"] = job["check"]
        original = peer["steps"][0]
        for change in ({"check": "unit-order"}, {"revision": "b" * 40}):
            with self.subTest(change=change):
                peer["steps"][0] = dict(original, **change)
                self.save("jobs.json", page)
                out = self.cli(*CI, code=1)
                self.assertEqual(out["status"], "BLOCKED")
                self.assertNotIn("Comparable peer", str(out))

    def test_wrong_run_attempt_revision_or_workspace(self):
        original = self.read("target.json")
        for change in ({"repository": "other/proj"}, {"revision": "b" * 40},
                       {"attempt": 3}, {"run": 72},
                       {"changes": ["importer.py"], "snapshot": "local-b"}):
            self.save("target.json", dict(original, **change))
            with self.subTest(change=change):
                self.assertEqual(self.cli(*CI, code=1)["status"], "BLOCKED")
        self.save("target.json", original)
        page = self.read("jobs.json")
        page["jobs"][0]["tested_sha"] = "b" * 40
        self.save("jobs.json", page)
        self.assertEqual(self.cli(*CI, code=1)["status"], "BLOCKED")

    def test_full_sha256_identity_is_preserved_without_prefix_matching(self):
        revision = "a" * 40 + "b" * 24
        target = dict(self.read("target.json"), revision=revision)
        run = self.read("run.json")
        run["workflow_run"]["head_sha"] = revision
        page = self.read("jobs.json")
        for job in page["jobs"]:
            job.update(head_sha=revision, tested_sha=revision)
        self.save("target.json", target)
        self.save("run.json", run)
        self.save("jobs.json", page)
        out = self.cli(*CI)
        self.assertEqual(out["revision"], revision)
        self.assertEqual(out["assessment"], "PASS")
        self.save("saved.json", out)
        self.assertEqual(self.cli("validate", "saved.json"), out)
        self.save("target.json", dict(target, revision=revision[:40]))
        self.assertEqual(self.cli(*CI, code=1)["status"], "BLOCKED")
        for invalid in (revision[:41], revision[:63], revision + "0", "0" * 40, "0" * 64):
            self.save("target.json", dict(target, revision=invalid))
            self.cli(*CI, code=2)

    def test_label_and_event_conflicts(self):
        data = self.read("issue.json")
        for changes in ({"workflow_run": self.read("run.json")["workflow_run"]},
                        {"head_sha": "b" * 40},
                        {"issue": dict(data["issue"], repository={"full_name": "other/demo"})},
                        {"issue": dict(data["issue"], labels=[{"name": "ai-investigate"},
                                                              {"name": "ai-review"}])},
                        {"issue": dict(data["issue"], number=10)},
                        {"issue": dict(data["issue"], head_sha="b" * 40)},
                        {"label": {"name": "ai-implement"}}):
            self.save("issue.json", dict(data, **changes))
            with self.subTest(fields=changes.keys()):
                self.assertEqual(self.cli(*ISSUE, code=1)["status"], "BLOCKED")


if __name__ == "__main__":
    unittest.main()
