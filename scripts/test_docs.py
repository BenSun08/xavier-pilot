"""Check public navigation without loading owner-local inputs or fetching URLs."""
from pathlib import Path
import re
import unittest

from check_m1a import LINK
from verifier_copy import check as check_verifier

ROOT = Path(__file__).resolve().parents[1]
# Public entry points and guides. Keep the pinned package's stricter checks separate.
PAGES = (
    "AGENTS.md", "README.md", "CONTRIBUTING.md", "GLOSSARY.md",
    "README.zh-CN.md", "CHANGELOG.md", "docs/releases/0.1.0.md",
    "docs/roadmap.md", "docs/verification-history.md", "docs/architecture.md",
    "docs/implementation-plan.md", "docs/scenarios.md", "docs/xavier-pilot-review.html",
    "docs/adr/0001-first-party-skills.md",
    "software-engineering/examples/launch.md", "software-engineering/examples/project-handoff.md",
    "software-engineering/examples/essential/brief.md",
    "software-engineering/examples/essential/proposal.md",
    "software-engineering/examples/essential/review-brief.md",
    "software-engineering/examples/essential/plan.md",
    "software-engineering/examples/essential/delegation.md",
    "software-engineering/examples/essential/handoff.md", "software-engineering/workflows/essential.md",
    "software-engineering/examples/demo/decisions.md", "software-engineering/references/working-rules.md",
    "software-engineering/README.md", "software-engineering/playbook/pilot.md",
    "software-engineering/playbook/impact.md", "software-engineering/playbook/interrogate.md",
    "software-engineering/playbook/arena.md", "software-engineering/playbook/eval.md",
    "software-engineering/playbook/delivery.md", "software-engineering/examples/delivery/route.md",
    "software-engineering/examples/delivery/incident.md",
    "software-engineering/playbook/distribution.md", "software-engineering/playbook/offline.md",
    "software-engineering/evals/m15/cases.md", "software-engineering/evals/m15/plan.md",
    "software-engineering/evals/m16/README.md",
    "software-engineering/evals/m16/comparisons.md",
    "software-engineering/evals/m16/readiness.md",
    "software-engineering/references/templates.md",
    "software-engineering/examples/journeys/README.md",
    "software-engineering/playbook/retrospective.md",
    "software-engineering/examples/retrospective/ledger.md",
    "software-engineering/examples/retrospective/recurrence.md",
    # The standalone proposal forbids all links. test_retrospective checks it without following any.
    "software-engineering/playbook/essential.md", "software-engineering/playbook/start.md",
    "software-engineering/playbook/diagnose.md", "software-engineering/playbook/learn.md",
    "software-engineering/examples/orchard/spec.md", "software-engineering/examples/orchard/plan.md",
    "software-engineering/examples/orchard/exercise.md", "software-engineering/examples/orchard/hints.md",
    "software-engineering/examples/orchard/explanation.md",
    "software-engineering/playbook/resume.md", "software-engineering/evals/manual.md",
    "software-engineering/evals/m7/README.md", "software-engineering/evals/m8/README.md",
    "software-engineering/evals/m9/README.md", "software-engineering/examples/observations.md",
)


def anchors(page):
    text = page.read_text(encoding="utf-8")
    if page.suffix == ".html":
        return set(re.findall(r'\bid="([^"]+)"', text))
    # Our linked headings are unique, plain ATX headings.
    headings = re.findall(r"^#{1,6} (.+)$", text, re.MULTILINE)
    return {re.sub(r"[^\w -]", "", h.strip().lower()).replace(" ", "-") for h in headings}


def valid_link(page, link):
    filename, _, fragment = link.partition("#")
    if Path(filename).is_absolute():
        return False
    target = (page.parent / filename).resolve() if filename else page
    if not target.is_relative_to(ROOT) or not target.is_file():
        return False
    relative = target.relative_to(ROOT).as_posix()
    if relative == "PROJECT.md" or relative.startswith("docs/product/"):
        return False
    return not fragment or (relative in PAGES and fragment in anchors(target))


class Documentation(unittest.TestCase):
    def test_local_navigation(self):
        self.assertEqual(check_verifier(), "unchanged")
        for name in PAGES:
            page = ROOT / name
            text = page.read_text(encoding="utf-8")
            links = re.findall(r'\bhref="([^"]+)"', text) if page.suffix == ".html" else LINK.findall(text)
            for link in links:
                if not link.startswith("https://"):
                    with self.subTest(page=name, link=link):
                        self.assertTrue(valid_link(page, link), link)

    def test_both_languages_offer_the_same_first_run(self):
        commands = []
        for page, other in (("README.md", "README.zh-CN.md"), ("README.zh-CN.md", "README.md")):
            body = (ROOT / page).read_text(encoding="utf-8")
            self.assertIn(other, LINK.findall(body))
            self.assertIn("docs/releases/0.1.0.md", [link.partition("#")[0] for link in LINK.findall(body)])
            blocks = re.findall(r"```sh\n(.*?)\n```", body, re.DOTALL)
            self.assertTrue(blocks)
            self.assertIn("scripts/pilot.py event workflow_run", blocks[0])
            self.assertIn("analysis PASS · build FAIL", body)
            commands.append(blocks)
        self.assertEqual(commands[0], commands[1])

    def test_reject_missing_targets_and_escapes(self):
        for link in ("missing.md", "docs/roadmap.md#missing", "#missing", "../README.md",
                     "PROJECT.md", "docs/product/local.md",
                     "docs/xavier-pilot-review.html#missing", str(ROOT / "README.md")):
            with self.subTest(link=link):
                self.assertFalse(valid_link(ROOT / "README.md", link), link)


if __name__ == "__main__":
    unittest.main()
