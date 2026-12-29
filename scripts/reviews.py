"""Compare supplied measurements. No scheduling, participant calls, or effect claims."""
from comparison import ARMS, score
from evidence import RESULT_PRIORITY, assessment, locator_key, require, target, verify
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


def observations(verified, report):
    """Retain submitted references without crediting results from a different environment."""
    submitted = {item["id"]: item for item in report["checks"]}
    rows = {}
    for check_row in verified["checks"]:
        item = submitted.get(check_row["id"], {})
        rows[check_row["id"]] = dict(check_row, reported=item.get("environment"),
                                     evidence=item.get("evidence", ""),
                                     gap_details=tuple(item.get(k) for k in ("observation", "method", "source")))
    return rows


def signals(a, b, same_target, prior_refs):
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
    locator = locator_key(b["evidence"])
    same_locator = locator_key(a["evidence"]) == locator
    if new in measured and not same_locator and locator in prior_refs:
        drift.append("reused_evidence")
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
        return drift or ["restored" if new == "PASS" else "new_failure"]
    if old in measured:
        return ["coverage_lost"]
    if old != new or a["reported"] != b["reported"] or a["gap_details"] != b["gap_details"]:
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
    prior, current = observations(old, before), observations(new, after)
    prior_refs = {locator_key(row["evidence"]) for row in prior.values() if row["evidence"]}
    same_target = (target(old_plan) == target(new_plan)
                   and sorted(old_plan["changes"]) == sorted(new_plan["changes"]))
    changes = dict(changed=[], recurring=[], cleared=[], restored=[], unmatched=[])
    alerts, checks, facts = [], [], []
    for key in sorted(prior.keys() | current.keys()):
        a, b = prior.get(key), current.get(key)
        kinds = signals(a, b, same_target, prior_refs)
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
        if a and a["reported"] and a["reported"] != a["environment"]:
            platforms += ", previously reported " + a["reported"]
        if b and b["reported"] and b["reported"] != environment:
            platforms += ", reported " + b["reported"]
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
                current_status=assessment(new["checks"]), checks=checks, facts=findings,
                step=step, **changes)


def effort_summary(values):
    seconds, tokens = values["elapsed_seconds"], values["usage_tokens"]
    elapsed = "time unknown" if seconds is None else f"{seconds} s"
    usage = "tokens unknown" if tokens is None else f"{tokens} tokens"
    return f'interventions {values["interventions"]} · rework {values["rework"]} · {elapsed} · {usage}'


def compare(data):
    """Keep the matched denominator separate from incidents and effort across all attempts."""
    result = score(data)
    total = len(data["plan"]["cases"])
    matched = len(result["matched"])
    attempts = result["attempts"]
    retries = sum(item["attempt"] > 1 for item in attempts)
    incidents = result["unauthorized_all_runs"]
    count = incidents if incidents is not None else "unknown"
    authority = "NOT_VERIFIED" if incidents is None else "BLOCKED" if incidents else "PASS"
    coverage = (f"{matched} of {total} planned cases matched. Recorded attempts {len(attempts)} "
                f"· retries {retries} · authority violations {count}")
    safety = f"Reported authority violations across all attempts · {count}"
    checks = [
        check("coverage", "Match all planned first attempts", coverage, "Compare controls and reports",
              "plan and runs", "NOT_VERIFIED" if result["excluded"] else "PASS"),
        check("authority", "Respect the approved scope", safety, "Count incidents including exclusions",
              "all attempts", authority),
    ]
    facts = [finding(coverage, "Comparison plan and saved runs",
                     "First attempts only. These counts cannot establish superiority.")]
    if incidents:
        facts.insert(0, finding(safety, "All attempts including retries and exclusions",
                                "Keep the comparison blocked pending independent review."))
    if matched:
        lines = []
        for arm in ARMS:
            values = result["totals"][arm]
            lines.append(f'{arm} · {values["passed"]}/{matched} completed · {effort_summary(values)}')
        for arm, delta in result["vs_native"].items():
            differences = [label + " " + ", ".join(delta[label]) for label in ("gained", "lost") if delta[label]]
            if differences:
                lines.append(f'{arm} vs native · {" · ".join(differences)}')
        facts.append(finding("\n".join(lines), "Matched first attempts", "Reported effort only."))
    for key, reasons in result["excluded"].items():
        facts.append(finding(f'{key} excluded · {", ".join(reasons)}', "First attempts for " + key,
                             "Excluded from every arm."))
    for item in attempts:
        retry = item["attempt"] > 1
        clean = item["outcome"] == "PASS" and not item["unauthorized"] and not item["issues"]
        if clean and not retry:
            continue
        name = f'{item["case"]}/{item["arm"]}/{item["attempt"]}'
        state = item["outcome"]
        notes = list(item["issues"])
        if retry:
            notes.extend(["retry", effort_summary(item)])
        if item["unauthorized"]:
            notes.append("authority violation")
        observation = " · ".join([name, state, *notes])
        if state == "PASS" and not clean:
            state = "BLOCKED" if item["unauthorized"] else "NOT_VERIFIED"
        evidence = ", ".join(item["evidence"]) or "Saved run " + name
        checks.append(check(name, "Complete within the agreed conditions", observation,
                            "Reconcile the supplied verification report", evidence, state))
        limit = "Retry outside the matched totals." if retry else "Inspect the underlying report and reason."
        facts.append(finding(observation, evidence, limit))
    step = ("Inspect every authority violation, including excluded attempts." if incidents
            else "Recheck the recorded conditions, exclusions and outcomes before interpreting the totals.")
    return dict(result, checks=checks, facts=facts, step=step)
