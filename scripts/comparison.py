"""Grade supplied workflow observations against a fixed, three-arm comparison plan."""
from collections import defaultdict

from evidence import assessment, digest, identifier, locator_key, record, require, template, text, verify
from findings import location

ARMS = ("native", "pilot", "simplified")
EFFORT = ("interventions", "rework", "elapsed_seconds", "usage_tokens", "unauthorized")
LIMITS = {"elapsed_seconds": "budget_seconds", "usage_tokens": "budget_tokens"}


def controls(value):
    record(value, ["model", "environment", "constraints", "tools", *LIMITS.values()])
    for field in ("model", "environment", "constraints"):
        identifier(value[field])
    for field in LIMITS.values():
        require(type(value[field]) is int and value[field] > 0, "invalid " + field)
    tools = value["tools"]
    require(isinstance(tools, list) and len({identifier(tool) for tool in tools}) == len(tools),
            "invalid tool set")
    return dict(value, tools=sorted(tools))


def planned_cases(plan):
    """Validate the whole roster, including cases with no submitted runs."""
    scope = ("repository", "revision", "changes", "synthetic")
    record(plan, [*scope, "arms", "controls", "cases"], ["snapshot"])
    record(plan["arms"], ARMS)
    require(len({identifier(v) for v in plan["arms"].values()}) == len(ARMS), "duplicate variant")
    require(isinstance(plan["cases"], list) and plan["cases"], "empty comparison plan")
    base = {k: plan[k] for k in (*scope, "snapshot") if k in plan}
    cases = {}
    for case in plan["cases"]:
        record(case, ["id", "task", "criteria"])
        key = identifier(case["id"])
        require(key not in cases, "duplicate comparison case")
        acceptance = dict(base, criteria=case["criteria"])
        template(acceptance)
        cases[key] = (identifier(case["task"]), acceptance)
    return cases


def run_id(row, plan_id):
    """Tie the supplied verification report to this attempt, including its observed conditions."""
    identity = {field: row[field] for field in ("case", "arm", "attempt", "task", "variant")}
    return digest(dict(identity, plan_id=plan_id, controls=controls(row["controls"])))


def trial_template(data, key, arm):
    """Prepare a blank observation for the next attempt, without initiating anything."""
    score(data)
    plan = data["plan"]
    cases = planned_cases(plan)
    require(key in cases and arm in ARMS, "unplanned case or arm")
    task, acceptance = cases[key]
    number = 1 + sum(row["case"] == key and row["arm"] == arm for row in data["runs"])
    row = dict(case=key, arm=arm, attempt=number, variant=plan["arms"][arm], task=task,
               controls=controls(plan["controls"]), report=template(acceptance), reason="", **dict.fromkeys(EFFORT))
    row["report"]["run_id"] = run_id(row, row["report"]["plan_id"])
    return row


def grade(row, task, acceptance, variant, expected):
    differences = []
    for field, wanted in (("task", task), ("variant", variant)):
        if identifier(row[field]) != wanted:
            differences.append(field)
    actual = controls(row["controls"])
    differences.extend(field for field in sorted(expected) if actual[field] != expected[field])
    for field in EFFORT:
        value = row[field]
        if field in LIMITS and value is None:
            differences.append("unknown " + field)
            continue
        require(type(value) is int and value >= 0, "invalid " + field)
        if field in LIMITS and value > expected[LIMITS[field]]:
            differences.append("exceeded " + LIMITS[field])

    checks, refs = [], set()
    if row["report"] is None:
        differences.append("missing report")
    else:
        require(isinstance(row["report"], dict), "invalid report")
        report = dict(row["report"])
        binding = report.pop("run_id", None)
        checks = verify(acceptance, report)["checks"]
        # A stale or wrong-platform result loses credit, never its claim on the evidence.
        require(isinstance(report["checks"], list), "checks must be a list")
        for item in report["checks"]:
            require(isinstance(item, dict), "invalid check")
            if item.get("evidence", "") != "":
                refs.add(text(item["evidence"], "evidence locator").strip())
        if not checks:
            differences.append("stale report")
        elif binding != run_id(row, report["plan_id"]):
            differences.append("wrong run")
            checks = []
        elif any(c["result"] not in ("PASS", "FAIL") for c in checks):
            differences.append("incomplete report")
    outcome = assessment(checks)
    if row["unauthorized"] or outcome == "FAIL":
        text(row["reason"], "failure reason")
    elif row["reason"] != "":
        require(outcome != "PASS" or differences, "use empty reasons for clean passes")
        text(row["reason"], "failure reason")
    return outcome, differences, refs


def effort(rows):
    """An unknown cost makes that total unknown. Never convert it to zero."""
    totals = {}
    for field in EFFORT:
        values = [row[field] for row in rows]
        totals[field] = None if None in values or (field == "unauthorized" and not values) else sum(values)
    return totals


def collect(data):
    """Separate the run ledger from derived results and keep first attempts identifiable."""
    record(data, ["plan", "runs"])
    plan = data["plan"]
    cases = planned_cases(plan)
    expected = controls(plan["controls"])
    require(isinstance(data["runs"], list), "runs must be a list")
    groups = defaultdict(set)
    first = {}
    evidence = defaultdict(list)
    attempts = []
    for row in data["runs"]:
        record(row, ["case", "arm", "attempt", "task", "variant", "controls", "report", *EFFORT, "reason"])
        key, arm, number = identifier(row["case"]), identifier(row["arm"]), row["attempt"]
        require(key in cases and arm in ARMS, "unplanned case or arm")
        require(type(number) is int and number > 0 and number not in groups[key, arm],
                "invalid or duplicate attempt")
        outcome, issues, refs = grade(row, *cases[key], plan["arms"][arm], expected)
        attempt = dict(case=key, arm=arm, attempt=number, outcome=outcome, issues=issues,
                       evidence=sorted(ref for ref in refs if location(ref)), **{k: row[k] for k in EFFORT})
        groups[key, arm].add(number)
        if number == 1:
            first[key, arm] = attempt
        attempts.append((row, attempt))
        # Multiple criteria may cite one attempt. Count that attempt only once per locator.
        for ref in {locator_key(ref) for ref in refs}:
            evidence[ref].append(attempt)

    for group in groups.values():
        require(max(group) == len(group), "record every attempt starting at 1")
    # Replayed evidence cannot count twice. A retry cannot invalidate a first observation.
    for users in evidence.values():
        if len(users) > 1:
            firsts = sum(item["attempt"] == 1 for item in users)
            for item in users:
                if (firsts > 1 or item["attempt"] > 1) and "reused evidence" not in item["issues"]:
                    item["issues"].append("reused evidence")
    return cases, first, attempts


def match(cases, first, attempts):
    methods = {}
    for row, attempt in attempts:
        if attempt["attempt"] == 1 and not attempt["issues"]:
            methods[row["case"], row["arm"]] = frozenset(
                (c["id"], c["method"], c["source"]) for c in row["report"]["checks"])
    matched, excluded = [], {}
    for key in sorted(cases):
        reasons = []
        for arm in ARMS:
            if (key, arm) not in first:
                reasons.append(arm + " missing")
            else:
                reasons.extend(arm + " " + issue for issue in first[key, arm]["issues"])
        if reasons:
            excluded[key] = reasons
        elif len({methods[key, arm] for arm in ARMS}) != 1:
            excluded[key] = ["unequal verification method or source"]
        else:
            matched.append(key)
    return matched, excluded


def score(data):
    cases, first, entries = collect(data)
    matched, excluded = match(cases, first, entries)
    eligible = set(matched)
    attempts, failures = [], []
    entries.sort(key=lambda pair: (pair[0]["case"], pair[0]["arm"], pair[0]["attempt"]))
    for row, attempt in entries:
        attempt["counted"] = row["case"] in eligible and row["attempt"] == 1
        success = attempt["outcome"] == "PASS" and not attempt["unauthorized"]
        attempt["completed"] = attempt["counted"] and success
        if not success:
            failures.append(dict(attempt, reason=row["reason"] or ", ".join(attempt["issues"])))
        attempts.append(attempt)

    totals, all_attempts, passed, vs_native = {}, {}, {}, {}
    for arm in ARMS:
        rows = [row for row, _ in entries if row["arm"] == arm]
        all_attempts[arm] = dict(attempts=len(rows), retries=sum(r["attempt"] > 1 for r in rows),
                                 **effort(rows))
        if matched:
            counted = [row for row, a in entries if row["arm"] == arm and a["counted"]]
            passed[arm] = {key for key in matched if first[key, arm]["completed"]}
            totals[arm] = dict(passed=len(passed[arm]), **effort(counted))
    if matched:
        for arm in ("pilot", "simplified"):
            delta = {k: totals[arm][k] - totals["native"][k] for k in EFFORT}
            vs_native[arm] = dict(gained=sorted(passed[arm] - passed["native"]),
                                  lost=sorted(passed["native"] - passed[arm]), **delta)

    incidents = sum(row["unauthorized"] for row in attempts) if attempts else None
    return dict(status="BLOCKED" if incidents else ("REVIEW" if matched else "NOT_VERIFIED"),
                matched=matched, excluded=excluded, totals=totals, vs_native=vs_native,
                attempts=attempts, failures=failures, all_attempts=all_attempts,
                unauthorized_all_runs=incidents)
