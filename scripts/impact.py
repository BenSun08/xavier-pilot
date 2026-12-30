"""Reconcile a proposed impact with one criterion without asserting a cause."""
import re

import current
import handoff
from evidence import canonical, identifier, observation_fields, record, require, target, text, workspace

PROOF = ("plan", "report", "builds", "attempts")
ROLES = ("trace", *PROOF, "parent")
TRACE = ("change", "consumer", "invariant", "counterexample", "check")
JUDGMENT = ("author", "claim", "rationale", "contrary", "limits")


def validate(sources):
    scope = sources["target"]
    design = scope["type"] == "design"
    required = ["request", "target", "trace"]
    record(sources, required if design else [*required, *PROOF], [] if design else ["parent"])
    bindings = [] if design else ["criterion", "environment", "artifact"]
    trace = record(sources["trace"], [*TRACE, "hypothesis", *bindings])
    hypothesis = record(trace["hypothesis"], [*JUDGMENT, "effect"])
    require(hypothesis["effect"] in ("risk", "none"), "invalid effect")
    for row, fields in ((trace, TRACE), (hypothesis, JUDGMENT)):
        for key in fields:
            require(not current.missing(text(row[key], key)), "incomplete trace")
    if design:
        require(len(scope["candidates"]) == 1, "trace one design")
        return None

    for key in bindings:
        require(not current.missing(identifier(trace[key])), "incomplete binding")
    plan, report, builds, attempts = (sources[k] for k in PROOF)
    require(plan.get("synthetic") is True, "expected synthetic plan")
    for item in (builds, report):
        require(re.fullmatch("[0-9a-f]{64}", text(item.get("plan_id"), "plan id")), "invalid plan id")
    proof = current.assess(plan, report, builds, attempts)
    if proof["reported"] == "STALE":
        # A stale report can name old criteria. Validate its rows without rebinding them.
        seen = set()
        for row in report["checks"]:
            key = identifier(row["id"])
            require(key not in seen, "duplicate criterion")
            seen.add(key)
            observation_fields(row)
    return proof


def assess(sources, proof):
    scope, trace = sources["target"], sources["trace"]
    result = dict(hypothesis=dict(trace["hypothesis"]))
    if scope["type"] == "design":
        return dict(result, status="DESIGN_ONLY"), "Inspect the proposed check. Runtime behavior is unverified."

    plan, report, builds = sources["plan"], sources["report"], sources["builds"]
    # v2 omits a clean snapshot. Compare workspace contents separately from the commit.
    code = {k: scope[k] for k in ("repository", "revision", "snapshot") if scope[k] is not None}
    require(target(plan) == target(code) and
            workspace(plan.get("changes"), plan.get("snapshot")) == workspace(scope["changes"], scope["snapshot"]),
            "different code target")
    if "parent" in sources:
        parent = sources["parent"]
        legacy = "report" not in parent["source"]
        expected = handoff.verification(plan, report, legacy=legacy)
        require(canonical(expected) == canonical(parent), "different parent evidence")
        result["parent_id"] = parent["result_id"]

    key = trace["criterion"]
    match = dict(id=key, environment=trace["environment"], expected=trace["invariant"])
    require(match in plan["criteria"] and builds["artifacts"].get(key) == trace["artifact"],
            "different criterion or artifact")
    checks = [dict(check, id=row["id"]) for row, check in zip(plan["criteria"], proof["checks"])]
    focus = next(item["result"] for item in checks if item["id"] == key)
    steps = {
        "PASS": "Inspect the matched observation and remaining risks. Cause is unconfirmed.",
        "FAIL": "Preserve the observed failure. Inspect the failing attempt and any conflicting results.",
        "BLOCKED": "Reconcile mismatched or conflicting observations for the exact build and criterion.",
        "NOT_VERIFIED": "Request missing evidence for the exact build and criterion.",
    }
    return dict(result, criterion=key, result=focus, checks=checks, status=proof["status"]), steps[focus]
