"""Reconcile a required plan against independent observations."""
import copy
import unittest

from evidence import template, verify

REPO = "demo/importer"
SHA = "a" * 40
TARGET = {"repository": REPO, "revision": SHA}
PLAN = {**TARGET, "criteria": [
    {"id": "order", "environment": "macos", "expected": "Rows keep input order"},
    {"id": "startup", "environment": "windows", "expected": "Packaged GUI opens"},
]}


def complete():
    data = template(PLAN)
    for row in data["checks"]:
        row.update(result="PASS", method="Replay the agreed example", observation="Observed expected behavior",
                   evidence="report.log#42", source="direct")
    return data


class Verification(unittest.TestCase):
    def test_unobserved_changes_are_not_an_exact_snapshot(self):
        for change in ({"changes": None}, {"changes": ["importer.py"]},
                       {"changes": ["../elsewhere"], "snapshot": "s1"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                template(dict(PLAN, **change))

    def test_reproducible_checks_and_missing_methods(self):
        rows = template(PLAN)["checks"]
        self.assertEqual([row["result"] for row in rows], ["NOT_VERIFIED"] * 2)
        self.assertEqual(rows[0]["method"], "")
        report = complete()
        for result in ("PASS", "FAIL"):
            for bad in ("", " ", None):
                report["checks"][0].update(method=bad, result=result)
                with self.subTest(result=result, bad=bad), self.assertRaises(ValueError):
                    verify(PLAN, report)
        del report["checks"][0]["method"]
        with self.assertRaises(ValueError):
            verify(PLAN, report)

    def test_old_missing_status_is_normalized_without_changing_the_input(self):
        report = complete()
        row = report["checks"][1]
        row.update(result="NOT VERIFIED", observation="", source="none", method="", evidence="")
        checks = verify(PLAN, report)["checks"]
        self.assertEqual(checks[1]["result"], "NOT_VERIFIED")
        self.assertEqual(row["result"], "NOT VERIFIED")
        self.assertEqual(checks[0]["expected"], PLAN["criteria"][0]["expected"])
        self.assertEqual(checks[0]["method"], "Replay the agreed example")
        row.update(result="BLOCKED")
        with self.assertRaises(ValueError):
            verify(PLAN, report)

    def test_report_does_not_define_its_own_coverage(self):
        self.assertEqual(verify(PLAN, complete())["status"], "PASS")
        report = complete()
        report["checks"].pop()
        out = verify(PLAN, report)
        self.assertEqual(out["status"], "NOT VERIFIED")
        self.assertIn("startup", str(out["gaps"]))
        self.assertEqual(out["checks"][1]["environment"], "windows")
        self.assertEqual(verify(PLAN, template(PLAN))["status"], "NOT VERIFIED")

    def test_failures_survive_blockers_and_blank_evidence(self):
        data = complete()
        data["checks"][0]["result"] = "FAIL"
        data["checks"][1].update(result="BLOCKED", observation="No Windows", evidence="")
        self.assertEqual(verify(PLAN, data)["status"], "FAIL")
        data["checks"][0]["evidence"] = " "
        with self.assertRaises(ValueError):
            verify(PLAN, data)

    def test_version_scope_and_criteria_drift(self):
        for change in ({"repository": "other/demo"}, {"revision": "b" * 40},
                       {"snapshot": "local-1"}, {"plan_id": "c" * 64}):
            self.assertEqual(verify(PLAN, {**complete(), **change})["status"], "BLOCKED")
        changed = copy.deepcopy(PLAN)
        changed["criteria"][0]["expected"] = "New goal"
        self.assertEqual(verify(changed, complete())["status"], "BLOCKED")
        data = complete()
        data["checks"][1]["environment"] = "macos"
        self.assertEqual(verify(PLAN, data)["status"], "BLOCKED")

    def test_reject_invalid_results(self):
        for change in ({"id": "extra"}, {"id": "startup"}, {"result": "OK"},
                       {"observation": ""}, {"source": "guessed"}, {"approved": True}):
            data = complete()
            data["checks"][0].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                verify(PLAN, data)
        for rows in ([], PLAN["criteria"] * 2):
            with self.assertRaises(ValueError):
                template({**PLAN, "criteria": rows})

    def test_wrong_platform_does_not_erase_valid_failure(self):
        data = complete()
        data["checks"][0].update(result="FAIL", source="owner", observation="SECRET")
        data["checks"][1]["environment"] = "macos"
        out = verify(PLAN, data)
        self.assertEqual(out["status"], "FAIL")
        self.assertEqual(out["checks"][1]["result"], "BLOCKED")


if __name__ == "__main__":
    unittest.main()
