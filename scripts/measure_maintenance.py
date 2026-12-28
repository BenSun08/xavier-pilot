"""Measure maintenance alerts on a fixed, synthetic set of ordered snapshot pairs."""
import json
from pathlib import Path

from evidence import require, template
from handoff import digest
from pilot import read
from reviews import maintenance

EXAMPLES = Path(__file__).resolve().parents[1] / "software-engineering/examples"

# One case per pair. Labels ask whether the operator needs a NEW investigation.
# A distinct file may mirror one run. An overwritten log may hide a fresh run.
# The detector gets the four snapshots only, never these labels or case names.
# name, older result, newer result, variation, expected alert
CASES = (
    ("steady-pass", "PASS", "PASS", "", False),
    ("repeated-pending", "NOT_VERIFIED", "NOT_VERIFIED", "", False),
    ("same-blocker", "BLOCKED", "BLOCKED", "", False),
    ("failed-report-replayed", "FAIL", "FAIL", "reuse", False),
    ("reported-recovery", "FAIL", "PASS", "", False),
    ("coverage-restored", "NOT_VERIFIED", "PASS", "", False),
    ("unblocked", "BLOCKED", "PASS", "", False),
    ("new-revision-passing", "PASS", "PASS", "revision", False),
    ("rows-reordered", "PASS", "PASS", "reorder", False),
    ("mirrored-log", "FAIL", "FAIL", "mirror", False),
    ("repeat-failure", "FAIL", "FAIL", "", True),
    ("repeat-across-revisions", "FAIL", "FAIL", "revision", True),
    ("regression", "PASS", "FAIL", "", True),
    ("first-failure", "NOT_VERIFIED", "FAIL", "", True),
    ("failed-after-block", "BLOCKED", "FAIL", "", True),
    ("observation-lost", "PASS", "MISSING", "", True),
    ("failure-unverified", "FAIL", "NOT_VERIFIED", "", True),
    ("new-blocker", "PASS", "BLOCKED", "", True),
    ("removed-check", "FAIL", "PASS", "remove", True),
    ("added-check", "PASS", "PASS", "add", True),
    ("expectation-changed", "PASS", "PASS", "expected", True),
    ("target-changed", "PASS", "PASS", "environment", True),
    ("method-changed", "PASS", "PASS", "method", True),
    ("provenance-changed", "PASS", "PASS", "source", True),
    ("conflicting-results", "FAIL", "PASS", "reuse", True),
    ("log-overwritten", "FAIL", "FAIL", "reuse", True),
)


def snapshots(older, newer, variation):
    """Vary startup only. The order criterion keeps both plans nonempty."""
    old, new = (read(EXAMPLES / "plan.json") for _ in range(2))
    if variation == "revision":
        new["revision"] = "b" * 40
    elif variation == "expected":
        new["criteria"][1]["expected"] = "Splash screen appears"
    elif variation == "environment":
        new["criteria"][1]["environment"] = "linux"
    elif variation == "remove":
        new["criteria"].pop()
    elif variation == "add":
        old["criteria"].pop()
    else:
        require(variation in ("", "reuse", "reorder", "method", "source", "mirror"), "unknown variation")

    def report(plan, result, locator):
        data = template(plan)
        for row in data["checks"]:
            state = result if row["id"] == "startup" else "PASS"
            if state == "BLOCKED":
                row.update(result=state, observation="Package unavailable")
            elif state in ("PASS", "FAIL"):
                row.update(result=state, method="Repeat agreed check", source="direct",
                           observation="Succeeded" if state == "PASS" else "Failed",
                           evidence=locator if row["id"] == "startup" else "order.log#L1")
            else:
                require(state in ("NOT_VERIFIED", "MISSING"), "invalid fixture result")
        if result == "MISSING":
            data["checks"].pop()
        return data

    before = report(old, older, "run-a.log#L1")
    locator = {"reuse": "run-a.log#L1", "mirror": "archive.log#L1"}.get(variation, "run-b.log#L1")
    after = report(new, newer, locator)
    if variation == "reorder":
        after["checks"].reverse()
    elif variation == "source":
        after["checks"][1]["source"] = "owner"
    elif variation == "method":
        after["checks"][1]["method"] = "Inspect screenshot"
    return old, before, new, after


# Recorded before changing the local prototype. Every other pair returned REVIEW.
# Lock the four inputs per case so fixture changes cannot silently reuse old scores.
BASELINE_INPUTS = "ee23ba9194bef331e4bd24ccf6f87dd9be4fcb1d2dfefe0ea671edf44fa99176"
BASELINE_QUIET = {"steady-pass", "new-revision-passing", "rows-reordered",
                  "method-changed", "provenance-changed"}


def score(labels, detected):
    """One binary decision per complete pair. Keep both false-alert denominators visible."""
    require(detected <= labels.keys() and all(type(label) is bool for label in labels.values()),
            "unknown alert or invalid label")
    expected = {name for name, alert in labels.items() if alert}
    missed = sorted(expected - detected)
    false = sorted(detected - expected)
    negatives = len(labels) - len(expected)
    return dict(tp=len(expected & detected), tn=negatives - len(false), fp=len(false), fn=len(missed),
                false_positive_rate=len(false) / negatives if negatives else None,
                false_alert_share=len(false) / len(detected) if detected else None,
                false_alerts=false, missed_alerts=missed)


def evaluate():
    pairs = {name: snapshots(a, b, variation) for name, a, b, variation, _ in CASES}
    require(len(pairs) == len(CASES) and digest(pairs) == BASELINE_INPUTS,
            "inputs changed, remeasure the prototype on the same pairs")
    labels = {name: alert for name, *_, alert in CASES}
    detected = set()
    for name, inputs in pairs.items():
        status = maintenance(*inputs)["status"]
        require(status in ("REVIEW", "IGNORED"), "unscored comparison")
        if status == "REVIEW":
            detected.add(name)
    return dict(synthetic=True, pairs=len(pairs), unique_inputs=len({digest(pair) for pair in pairs.values()}),
                expected_alerts=sum(labels.values()), excluded=[],
                inputs_sha256=BASELINE_INPUTS, prototype=score(labels, pairs.keys() - BASELINE_QUIET),
                current=score(labels, detected))


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
