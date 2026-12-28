"""Compare supplied measurements. No scheduling, participant calls, or effect claims."""
from evidence import RESULT_PRIORITY, require, target, verify
from findings import check, finding, location

DEFINITION_DRIFT = {"added", "removed", "expectation_changed", "environment_changed"}
EVIDENCE_DRIFT = {"method_changed", "source_changed", "conflict", "reused_evidence"}
QUIET = {"unchanged", "replayed", "persistent_gap", "cleared", "restored"}
LIMITS = {
    "recurring": "Distinct locators cannot prove independent runs or a common cause.",
    "replayed": "The same evidence cannot establish another run.",
    "persistent_gap": "The original gap remains open.",
    "cleared": "Confirm the reported recovery independently.",
    "restored": "Confirm the restored coverage independently.",
}


def signals(a, b, same_target):
    """Compare one planned criterion. A changed measurement cannot establish a fix."""
    if not a or not b:
        return ["added" if b else "removed"]
    drift = []
    if a["expected"] != b["expected"]:
        drift.append("expectation_changed")
    if a["environment"] != b["environment"]:
        drift.append("environment_changed")
    if drift:
        return drift

    old, new = a["result"], b["result"]
    measured = ("PASS", "FAIL")
    same_locator = a["evidence"].strip() == b["evidence"].strip()
    if old in measured and new in measured:
        for field in ("method", "source"):
            if a[field] != b[field]:
                drift.append(field + "_changed")
        if same_locator:
            if old != new or a["observation"] != b["observation"]:
                drift.append("conflict")
            elif not same_target:
                drift.append("reused_evidence")
            return drift or ["replayed"]
        if drift:
            return drift
        if new == "FAIL":
            return ["recurring" if old == "FAIL" else "regression"]
        return ["cleared" if old == "FAIL" else "unchanged"]
    if new in measured:
        if same_locator:
            return ["conflict"]
        return ["restored" if new == "PASS" else "new_failure"]
    if old in measured:
        return ["coverage_lost"]
    if old != new or (new == "BLOCKED" and a["observation"] != b["observation"]):
        return ["gap_changed"]
    return ["persistent_gap"]


def pointer(side, key, row):
    if not row:
        return f"{side} plan (absent {key})"
    return side + " " + (row["evidence"] if location(row["evidence"]) else "check " + key)


def maintenance(old_plan, before, new_plan, after):
    """Reconcile both reports first. The caller supplies their chronological order."""
    old = verify(old_plan, before)
    new = verify(new_plan, after)
    require(old["repository"] == new["repository"], "maintenance repository mismatch")
    require(old_plan.get("synthetic", False) == new_plan.get("synthetic", False),
            "cannot mix synthetic and other observations")
    require(old["checks"] and new["checks"], "cannot compare stale evidence")
    prior, current = ({row["id"]: row for row in result["checks"]} for result in (old, new))
    reported = {row["id"]: row["environment"] for row in after["checks"]}
    same_target = (target(old_plan) == target(new_plan)
                   and sorted(old_plan["changes"]) == sorted(new_plan["changes"]))
    changes = dict(changed=[], recurring=[], cleared=[], restored=[], unmatched=[])
    alerts, checks, facts = [], [], []
    for key in sorted(prior.keys() | current.keys()):
        a, b = prior.get(key), current.get(key)
        kinds = signals(a, b, same_target)
        unmatched = bool(DEFINITION_DRIFT.intersection(kinds))
        drift = unmatched or bool(EVIDENCE_DRIFT.intersection(kinds))
        if unmatched:
            changes["unmatched"].append(key)
        elif kinds[0] in ("recurring", "cleared", "restored"):
            changes[kinds[0]].append(key)
        elif a["result"] != b["result"]:
            changes["changed"].append(key)
        alerts.extend(dict(id=key, kind=kind) for kind in kinds if kind not in QUIET)

        previous = a["result"] if a else "ABSENT"
        now = b["result"] if b else "ABSENT"
        verdict = now
        if now == "ABSENT" or (now == "PASS" and drift):
            verdict = "NOT_VERIFIED"
        environment = (b or a)["environment"]
        platforms = environment
        if a and b and a["environment"] != environment:
            platforms = a["environment"] + " → " + environment
        if key in reported and reported[key] != environment:
            platforms += ", reported " + reported[key]
        reason = ", ".join(kinds).replace("_", " ")
        observation = f"{key} ({platforms}) {previous} → {now} · {reason}"
        refs = pointer("before", key, a) + " / " + pointer("after", key, b)
        checks.append(check(key, "Comparable verification evidence", observation,
                            "Compare planned behavior, environment, method, source and evidence",
                            refs, verdict, environment))
        if verdict != "PASS" or kinds[0] in ("cleared", "restored"):
            limit = ("Check comparability before crediting any recovery." if drift else
                     LIMITS.get(kinds[0], "Reported observations only. The cause is unknown."))
            priority = (RESULT_PRIORITY.index(verdict), kinds[0] in QUIET)
            facts.append((priority, finding(observation, refs, limit)))

    # Put failures first, then active signals ahead of quiet rows with equal severity.
    findings = [fact for _, fact in sorted(facts, key=lambda item: item[0])]
    if not findings:
        findings.append(finding("All planned checks still report PASS.", "Both verification reports",
                                "A repeated report cannot establish another run."))
    step = ("Inspect the cited snapshots for changed coverage and distinct observations." if alerts
            else "No new alert. Check any remaining gaps before relying on the current report.")
    return dict(status="REVIEW" if alerts else "IGNORED", alerts=alerts,
                previous=target(old_plan), plans=[old["plan_id"], new["plan_id"]],
                current_status=new["status"], checks=checks, facts=findings,
                step=step, **changes)
