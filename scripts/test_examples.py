"""Exercise the documented synthetic workflow through the public CLI."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

from check_m1a import LINK, links

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = ROOT / "software-engineering"
D = DOMAIN / "examples"
SCOPE = ("--repo", "demo/importer", "--revision", "a" * 40)


class Examples(unittest.TestCase):
    def cli(self, *args, code=0):
        result = subprocess.run([sys.executable, "-B", str(ROOT / "scripts/pilot.py"), *args],
                                cwd=D, text=True, capture_output=True)
        self.assertEqual(result.returncode, code, result.stderr)
        if code == 2:
            self.assertEqual(result.stdout, "")
            self.assertNotIn("Traceback", result.stderr)
            return result.stderr
        self.assertEqual(result.stderr, "")
        return result.stdout if "--brief" in args else json.loads(result.stdout)

    def test_from_label_to_ci(self):
        issue = self.cli("event", "issues", "issue.json", *SCOPE, "--brief")
        self.assertIn("investigate", issue)
        self.assertNotIn("publish", issue)
        run = ("event", "workflow_run", "run.json", "--jobs", "jobs.json")
        out = self.cli(*run, *SCOPE)
        self.assertEqual(out["source"]["failed_jobs"], [{"id": 14, "steps": [4]}])
        self.assertEqual(out["source"]["successful_jobs"], [15])
        self.assertEqual(out["source"]["attempt"], 2)
        self.assertEqual(self.cli(*run, *SCOPE[:-1], "c" * 40, code=1)["status"], "BLOCKED")
        self.cli(*run, *SCOPE[:-1], "short", code=2)

    def test_from_checklist_to_review(self):
        empty = self.cli("template", "plan.json")
        self.assertEqual(len(empty["checks"]), 2)
        out = self.cli("verify", "plan.json", "failed.json", code=1)
        self.assertEqual(out["plan_id"], empty["plan_id"])
        self.assertEqual(out["status"], "FAIL")
        prompt = self.cli("verify", "plan.json", "pending.json", "--brief", code=1)
        self.assertIn("startup (windows) NOT_VERIFIED", prompt)
        self.assertIn("order (macos) PASS via direct", prompt)
        self.assertIn("No authority transfers", prompt)
        pr = self.cli("event", "pull_request", "pr.json", *SCOPE)
        self.assertEqual(pr["source"]["pr"], 7)
        prompt = self.cli("steward", "pr.json", "plan.json", "pending.json", "--brief", code=1)
        self.assertIn("Synthetic", prompt)
        self.assertIn("startup (windows) NOT VERIFIED", prompt)
        self.assertIn("order (macos) PASS via direct", prompt)
        self.assertIn("No authority transfers", prompt)

    def test_maintenance(self):
        out = self.cli("maintenance", "plan.json", "failed.json", "plan.json", "pending.json")
        self.assertEqual(out["changed"], ["startup"])
        self.assertEqual(out["cleared"], [])

    def test_exclusions(self):
        summary = self.cli("compare", "trials.json")
        self.assertEqual(summary["matched"], ["t1", "t3"])
        self.assertEqual(summary["excluded"], {"t2": ["pilot missing", "simplified missing"]})
        for row in summary["source"]["dataset"]["runs"]:
            for check in row["report"]["checks"]:
                name, number = check["evidence"].split("#L")
                self.assertEqual(name, "trial-observations.md")
                line = (D / name).read_text(encoding="utf-8").splitlines()[int(number) - 1]
                self.assertIn(f'{row["case"]} · {row["arm"]} · attempt {row["attempt"]} · {check["result"]}', line)
                self.assertIn(check["observation"], line)

    def test_skill_and_links(self):
        skill = DOMAIN / "skills/xavier-feature-verification"
        body = (skill / "SKILL.md").read_text(encoding="utf-8")
        match = re.match(r'---\nname: ([a-z-]+)\ndescription: (".*")\n---\n', body)
        self.assertIsNotNone(match)
        self.assertEqual(match[1], skill.name)
        self.assertIn("验收", json.loads(match[2]))
        links(skill, skill / "SKILL.md")
        with tempfile.TemporaryDirectory() as tmp:
            copy = shutil.copytree(skill, Path(tmp) / skill.name)
            links(copy, copy / "SKILL.md")
            self.assertEqual((copy / "SKILL.md").read_text(encoding="utf-8"), body)
            for term in ("PASS", "FAIL", "BLOCKED", "NOT_VERIFIED", "method", "independent review"):
                self.assertIn(term, body)
        for page in (ROOT / "README.md", ROOT / "AGENTS.md", ROOT / "docs/roadmap.md",
                     DOMAIN / "playbook/pilot.md", DOMAIN / "evals/manual.md",
                     DOMAIN / "evals/m7/README.md", D / "observations.md"):
            for link in LINK.findall(page.read_text(encoding="utf-8")):
                if not link.startswith("https://"):
                    target = (page.parent / link).resolve()
                    self.assertTrue(target.is_relative_to(ROOT) and target.is_file(), link)

    def test_synthetic_evidence_can_be_reopened(self):
        def line(root, ref):
            path, number = ref.split("#L")
            return (root / path).read_text(encoding="utf-8").splitlines()[int(number) - 1]

        issue = self.cli("event", "issues", "issue.json", "--target", "target.json")
        report = issue["source"]["report"]
        self.assertIn("def load", line(D / "demo", report["code"]))
        self.assertIn("def test_order", line(D / "demo", report["test"]))
        jobs = self.cli("event", "workflow_run", "run.json", "--jobs", "jobs.json", "--target", "target.json")
        failure = jobs["source"]["jobs"][0]["failure"]
        self.assertIn("from import_view", line(D / "demo", failure["frame"]))
        for name in ("pending.json", "failed.json"):
            out = self.cli("verify", "plan.json", name, code=1)
            self.assertTrue(out["synthetic"])
            for row in out["checks"]:
                if row["evidence"]:
                    entry = line(D, row["evidence"])
                    self.assertIn(row["id"], entry)
                    self.assertIn(row["result"], entry)


if __name__ == "__main__":
    unittest.main()
