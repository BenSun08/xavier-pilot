"""Check the named offline cases and saved local observations, never launch a host."""
import ast
import csv
from functools import lru_cache
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import unittest
import zipfile

from check_m1a import DOMAIN
from verifier_copy import ROLES

ROOT = DOMAIN.parent
INDEX = DOMAIN / "evals/m15/cases.md"
EXAMPLES = DOMAIN / "examples/journeys"


@lru_cache(maxsize=1)
def declared_tests():
    # Enumerate trusted repository modules. No path or command comes from the case text.
    return {f"{p.stem}.{node.name}" for p in (ROOT / "scripts").glob("test_*.py")
             for cls in ast.parse(p.read_bytes()).body if isinstance(cls, ast.ClassDef)
             for node in cls.body if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")}


def check_index(page):
    def rows(prefix):
        return [line[2:-2].split(" | ") for line in page.splitlines() if re.match(prefix, line)]

    def need(ok):
        if not ok:
            raise ValueError("incomplete or ambiguous offline index")

    roles = re.findall(r"^\| (\d\d) \| `(xavier-[a-z-]+)`", (ROOT / "docs/architecture.md").read_text(), re.M)
    need(len(roles) == 16 and {name for _, name in roles} == set(ROLES))
    cases = rows(r"^\| \d")
    expected = [number + category for number, _ in roles for category in "PANBR"]
    need([r[0] for r in cases] == expected)
    for i, (number, name) in enumerate(roles):
        title = f"### {number} · [{name}](../../skills/{name}/SKILL.md)"
        need(page.count(title) == 1)
        section = page.split(title)[1].split("\n### ")[0].split("\n## ")[0]
        for row in cases[i * 5:i * 5 + 5]:
            need(len(row) == 4 and f"| {row[0]} |" in section)
            need(all(len(field.strip()) >= 6 and field.strip().lower() not in {"unknown", "missing", "pending"}
                     for field in row[1:]))
    need(len({r[1] for r in cases}) == 80)

    sources = rows(r"^\| [ET]\d")
    original = re.findall(r"^\| ([ET]\d\d) \|", (ROOT / "docs/scenarios.md").read_text(), re.M)
    need(len(original) == 24 and [r[0] for r in sources] == original)
    tests = declared_tests()
    for row in sources:
        need(len(row) == 4 and row[1] in expected and len(row[2].strip()) >= 12)
        need(row[3].startswith("`") and row[3].endswith("`") and row[3][1:-1] in tests)


class OfflineReview(unittest.TestCase):
    def test_role_and_source_coverage(self):
        check_index(INDEX.read_text(encoding="utf-8"))

    def test_index_rejects_missing_duplicate_and_invented_checks(self):
        page = INDEX.read_text(encoding="utf-8")
        lines = page.splitlines()
        for i, line in enumerate(lines):
            if re.match(r"^\| (\d\d[PANBR]|[ET]\d\d) \|", line):
                with self.subTest(case=line[:5]):
                    with self.assertRaises(ValueError):
                        check_index("\n".join(lines[:i] + lines[i + 1:]))
        for broken in (page.replace("| 01A |", "| 01P |"), page.replace("| E02 |", "| E01 |"),
                       page.replace("`test_project_entry.", "`test_nonexistent."),
                       page.replace("xavier-discovery", "xavier-engineering")):
            with self.assertRaises(ValueError):
                check_index(broken)

    def test_independent_labels_and_abstention(self):
        with (EXAMPLES / "labels.csv").open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            self.assertEqual(reader.fieldnames, ["case", "message", "expected", "reason"])
            rows = list(reader)
        self.assertTrue(all(None not in row and row["reason"].strip() for row in rows))
        self.assertEqual([row["message"] for row in rows], [
            "Please open my January bill", "I cannot sign in", "I cannot sign in to see the bill",
            "Thanks", "Refund the duplicate charge", ""])
        self.assertEqual([row["case"] for row in rows], [f"A{i}" for i in range(1, 7)])
        expected = [row["expected"] for row in rows]
        self.assertEqual(expected, ["billing", "access", "abstain", "abstain", "billing", "abstain"])
        with (EXAMPLES / "predictions.csv").open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            self.assertEqual(reader.fieldnames, ["case", "baseline", "candidate", "retry"])
            predictions = list(reader)
        self.assertTrue(all(None not in row for row in predictions))
        self.assertEqual([r["case"] for r in predictions], [r["case"] for r in rows])
        for arm, errors in (("baseline", ["A3", "A6"]), ("candidate", ["A5"])):
            self.assertEqual([r["case"] for r, label in zip(predictions, expected) if r[arm] != label], errors)
        self.assertEqual([predictions[i]["baseline"] for i in (2, 5)], ["billing", "access"])
        self.assertEqual(predictions[4]["candidate"], "abstain")
        self.assertEqual([r["retry"] for r in predictions], ["", "", "", "", "billing", ""])

    def test_rendered_web(self):
        record = observations()["web"]
        self.assertEqual(record["html"], sha256((EXAMPLES / "ledger.html").read_bytes()).hexdigest())
        self.assertEqual(record["browser"], "Chrome 159.0.8154.113 headless")
        self.assertEqual(set(record["renders"]), {"ledger-520.png", "ledger-1100.png"})
        for width in (520, 1100):
            file = f"ledger-{width}.png"
            raw = (EXAMPLES / file).read_bytes()
            self.assertEqual(sha256(raw).hexdigest(), record["renders"][file])
            self.assertEqual(raw[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual([int.from_bytes(raw[p:p + 4], "big") for p in (16, 20)], [width, 720])
        expected = [{"width": w, "overflow": False, "direction": mode, "height": 44,
                     "color": "rgb(17, 94, 89)", "viewerDisabled": True,
                     "afterViewer": "No preview yet", "active": True, "outline": "solid",
                     "afterEditor": "Preview ready for record 7"}
                    for w, mode in ((520, "column"), (1100, "row"))]
        self.assertEqual(json.dumps(record["events"], sort_keys=True), json.dumps(expected, sort_keys=True))
        source = (EXAMPLES / "ledger.html").read_bytes()
        self.assertEqual(set(record["controls"]), {"previous", "access"})
        for name, old, new, delta in (
            ("previous", b"#115e59", b"#334155", {"color": "rgb(51, 65, 85)"}),
            ("access", b'id="viewer" disabled', b'id="viewer"', {"viewerDisabled": False}),
        ):
            self.assertEqual(source.count(old), 1)
            control = {"html": sha256(source.replace(old, new)).hexdigest(),
                       "events": [dict(row, **delta) for row in expected]}
            self.assertEqual(json.dumps(record["controls"][name], sort_keys=True),
                             json.dumps(control, sort_keys=True))

    def test_packaged_desktop(self):
        record = observations()["desktop"]
        self.assertEqual(record["runtime"], "Python 3.13.7, PySide6 6.11.2 offscreen")
        self.assertEqual(record["runner"], sha256((EXAMPLES / "pack.py").read_bytes()).hexdigest())
        data = io.BytesIO()
        with zipfile.ZipFile(data, "w") as bundle:
            bundle.writestr(zipfile.ZipInfo("__main__.py"), (EXAMPLES / "desktop.py").read_bytes())
        self.assertEqual(sha256(data.getvalue()).hexdigest(), record["package"])
        expected = [["id/7/2/5", "Loaded", "7, 2, 5", True],
                    ["id,id/1,2", "Duplicate column", "7, 2, 5", True],
                    ["id/007", "Loaded", "007", True]]
        self.assertEqual(json.dumps(record["events"]), json.dumps(expected))


def observations():
    raw = (EXAMPLES / "observations.json").read_text(encoding="utf-8")
    data = json.loads(raw)
    if (json.dumps(data, indent=2) + "\n" != raw or set(data) != {"target", "web", "desktop"}
            or data["target"] != "macOS x86_64, synthetic local samples only"
            or set(data["web"]) != {"browser", "html", "renders", "events", "controls"}
            or set(data["desktop"]) != {"runtime", "runner", "package", "events"}):
        raise ValueError("unexpected formatting or duplicate observation key")
    return data


if __name__ == "__main__":
    unittest.main()
