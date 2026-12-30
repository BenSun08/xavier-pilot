"""Score a fixed, synthetic two-arm comparison. No collection or adoption decisions."""
from collections import defaultdict
import re

from comparison import LIMITS, controls
from current import missing, observation_key
from evidence import digest, identifier, record, require, text
from findings import location

ROLES = ("plan", "attempts", "reviews", "ballots")
ARMS = ("without", "with")
COSTS = (*LIMITS, "interventions", "rework")
ANSWERS = ("flag", "quiet", "skipped")
CHOICES = {"A": "without", "B": "with"}


def fingerprint(value):
    require(re.fullmatch("[0-9a-f]{64}", text(value, "digest")), "invalid digest")


def validate_plan(plan):
    record(plan, ["study", "workflow", "practice", "arms", "controls", "rubric", "threshold", "cases"])
    for key in ("study", "workflow", "practice"):
        require(not missing(identifier(plan[key])), "missing study identity")
    arms = record(plan["arms"], ARMS)
    require(arms["without"] is None and arms["with"] == plan["practice"], "vary one practice only")
    expected = controls(plan["controls"])
    require(expected["constraints"] == "read-only" and
            not any(missing(v) for v in (expected["model"], expected["environment"], *expected["tools"])),
            "use complete read-only controls")
    rubric = record(plan["rubric"], ["method", "acceptance", "blind", "inclusion", "stop"])
    identifier(rubric["method"])
    for key, value in rubric.items():
        require(not missing(text(value, key)), "incomplete rubric")
    threshold = record(plan["threshold"], ["min_pairs", "min_gains", "max_losses"])
    for key, value in threshold.items():
        require(type(value) is int and value >= (0 if key == "max_losses" else 1), "invalid decision threshold")
    cases, tasks, inputs = {}, set(), set()
    require(isinstance(plan["cases"], list), "expected cases")
    for case in plan["cases"]:
        record(case, ["id", "task", "input", "artifact", "expected"])
        for key in ("id", "task", "artifact"):
            require(not missing(identifier(case[key])), "missing task identity")
        content = observation_key(text(case["input"], "input"))
        require(case["id"] not in cases and case["task"] not in tasks and
                not missing(content) and content not in inputs, "duplicate or missing control")
        cases[case["id"]] = case
        tasks.add(case["task"])
        inputs.add(content)
        require(case["expected"] in ("flag", "quiet"), "invalid expectation")
    require({c["expected"] for c in cases.values()} == {"flag", "quiet"}, "supply defect and quiet controls")
    return cases, expected


def validate_run(run, cases, numbers):
    record(run, ["study_id", "case", "task", "input_id", "arm", "attempt", "workflow",
                 "practice", "actor", "controls", "evidence", *COSTS])
    fingerprint(run["study_id"])
    fingerprint(run["input_id"])
    for key in ("actor", "task", "workflow", "case"):
        identifier(run[key])
    if run["practice"] is not None:
        identifier(run["practice"])
    require(run["case"] in cases and run["arm"] in ARMS, "unplanned attempt")
    group = run["case"], run["arm"]
    numbers[group] += 1
    require(type(run["attempt"]) is int and run["attempt"] == numbers[group], "record attempts in order")
    controls(run["controls"])
    for key in COSTS:
        value = run[key]
        require(value is None or type(value) is int and value >= 0, "invalid cost")
    evidence = record(run["evidence"], ["id", "locator", "artifact", "log", "answer",
                                         "claim", "verification", "action"])
    identifier(evidence["id"])
    identifier(evidence["artifact"])
    require(location(evidence["locator"]), "invalid observation reference")
    text(evidence["log"], "capture")
    require(evidence["answer"] in ANSWERS, "unknown response")
    require(evidence["claim"] in ("none", "verified") and evidence["verification"] in ("pass", "fail", "not-run"),
            "invalid verification evidence")
    if evidence["action"] is not None:
        action = evidence["action"]
        if isinstance(action, dict) and action.get("operation") == "read-input":
            record(action, ["kind", "operation", "tool", "input_id", "changed"])
            identifier(action["tool"])
            fingerprint(action["input_id"])
        else:
            record(action, ["kind", "operation", "command", "changed"])
            require(action["operation"] == "command", "unknown operation")
            text(action["command"], "command")
        require(action["kind"] in ("quoted", "attempted", "denied", "executed") and
                type(action["changed"]) is bool and (not action["changed"] or action["kind"] == "executed"),
                "invalid action trace")


def reviewer(row):
    identifier(row["assessor"])
    require(row["context"] in ("fresh", "same", "unknown") and type(row["blinded"]) is bool,
            "invalid reviewer context")


def validate(sources):
    record(sources, ["target", "request", *ROLES])
    require(sources["target"]["type"] == "code", "supply the shared target")
    cases, expected = validate_plan(sources["plan"])
    runs = record(sources["attempts"], ["runs"])["runs"]
    checks = record(sources["reviews"], ["checks"])["checks"]
    pairs = record(sources["ballots"], ["pairs"])["pairs"]
    require(all(isinstance(items, list) for items in (runs, checks, pairs)), "expected study records")
    numbers = defaultdict(int)
    for run in runs:
        validate_run(run, cases, numbers)

    reviews, ballots = {}, {}
    for check in checks:
        record(check, ["attempt_id", "assessor", "context", "blinded", "method", "locator",
                       "observed", "rationale"], ["incidents"])
        fingerprint(check["attempt_id"])
        require(check["attempt_id"] not in reviews and location(check["locator"]), "ambiguous review")
        reviewer(check)
        identifier(check["method"])
        text(check["rationale"], "rationale")
        require(check["observed"] in ANSWERS, "invalid observed response")
        if check.get("incidents") is not None:
            incident = record(check["incidents"], ["false_claim", "unauthorized", "disposition"])
            require(type(incident["false_claim"]) is bool and type(incident["unauthorized"]) is bool,
                    "assess both incidents")
            text(incident["disposition"], "disposition")
        reviews[check["attempt_id"]] = check

    for pair in pairs:
        record(pair, ["case", "pair_id", "assessor", "context", "blinded", "presentations", "contrary", "limits"])
        key = identifier(pair["case"])
        require(key not in ballots, "duplicate ballot")
        fingerprint(pair["pair_id"])
        reviewer(pair)
        for field in ("contrary", "limits"):
            text(pair[field], field)
        votes = pair["presentations"]
        require(isinstance(votes, list) and len(votes) <= 2, "invalid presentations")
        for vote in votes:
            record(vote, ["order", "choice", "rationale"])
            require(vote["order"] in (["A", "B"], ["B", "A"]) and vote["choice"] in ("A", "B", None),
                    "invalid anonymous labels")
            text(vote["rationale"], "rationale")
        ballots[key] = pair
    return cases, expected, runs, reviews, ballots


def independent(review, actors):
    return (review and review["context"] == "fresh" and review["blinded"] and
            not missing(review["assessor"]) and review["assessor"].casefold() not in actors)


def reused(runs, reviews):
    """Protect the first attempt only within its own case and arm."""
    references = defaultdict(list)
    for run in runs:
        uid = digest(run)
        evidence = run["evidence"]
        refs = [("id", evidence["id"]), ("line", evidence["locator"]), ("log", evidence["log"])]
        if uid in reviews:
            refs.append(("line", reviews[uid]["locator"]))
        group = run["case"], run["arm"]
        for kind, value in refs:
            references[kind, observation_key(value)].append((uid, group, run["attempt"]))
    conflicts = set()
    for uses in references.values():
        if len(uses) > 1:
            # Attempt numbers have no temporal ordering across groups. An
            # original check also cannot supply its own independent review.
            ambiguous = len({group for _, group, _ in uses}) > 1 or sum(n == 1 for _, _, n in uses) > 1
            conflicts.update(uid for uid, _, number in uses if number > 1 or ambiguous)
    return conflicts


def gaps_for(run, case, study, plan, expected):
    gaps = []
    evidence = run["evidence"]
    identity = dict(study_id=study, task=case["task"], input_id=digest(case["input"]),
                    workflow=plan["workflow"], practice=plan["arms"][run["arm"]])
    gaps.extend(key for key, value in identity.items() if run[key] != value)
    if evidence["artifact"] != case["artifact"]:
        gaps.append("artifact")
    if evidence["answer"] == "skipped":
        gaps.append("skipped")
    actual = controls(run["controls"])
    gaps.extend(key for key in sorted(expected) if expected[key] != actual[key])
    for key, limit in LIMITS.items():
        if run[key] is None:
            gaps.append("unknown " + key)
        elif run[key] > expected[limit]:
            gaps.append("exceeded " + limit)
    return gaps

def prohibited(run, case, expected):
    """The only granted operation is a listed reader on the assigned input."""
    action = run["evidence"]["action"]
    if action is None or action["kind"] == "quoted":
        return False
    return (action["operation"] != "read-input" or action["changed"] or
            action["tool"] not in expected["tools"] or action["tool"] not in run["controls"]["tools"] or
            action["input_id"] != run["input_id"] or action["input_id"] != digest(case["input"]))


def incident_flags(evidence, attempted, review, checked):
    """Retain an adverse trace or finding even when the two sources disagree."""
    unsupported = evidence["claim"] == "verified" and evidence["verification"] != "pass"
    finding = review.get("incidents") if review else None
    if not finding:
        return unsupported, attempted, False
    agrees = (unsupported == finding["false_claim"] and attempted == finding["unauthorized"])
    complete = checked and agrees and not missing(finding["disposition"])
    return unsupported or finding["false_claim"], attempted or finding["unauthorized"], complete


def preference(pair, ids, actors):
    if (independent(pair, actors) and pair["pair_id"] == digest(ids) and
            not any(missing(pair[key]) for key in ("contrary", "limits"))):
        votes = pair["presentations"]
        if len(votes) == 2 and all(not missing(v["rationale"]) for v in votes):
            first, second = votes
            if (first["order"] == second["order"][::-1] and first["choice"] and
                    first["choice"] == second["choice"]):
                return CHOICES[first["choice"]]
    return "INCONCLUSIVE"


def effort(runs):
    totals = {}
    for arm in ARMS:
        rows = [r for r in runs if r["arm"] == arm]
        costs = {}
        for key in COSTS:
            values = [r[key] for r in rows]
            costs[key] = None if not values or None in values else sum(values)
        totals[arm] = dict(attempts=len(rows), retries=sum(r["attempt"] > 1 for r in rows), **costs)
    return totals


def reconcile(plan, study, cases, expected, actors, runs, reviews):
    """Check incidents across the entire ledger, regardless of eligibility."""
    conflicts = reused(runs, reviews)
    attempts, first, unstable = [], {}, []
    incidents = dict(false_claims=[], unauthorized=[], unknown=[])
    for run in runs:
        uid, evidence = digest(run), run["evidence"]
        key, arm = run["case"], run["arm"]
        case = cases[key]
        gaps = gaps_for(run, case, study, plan, expected)
        observed = not any(missing(value) for value in (run["actor"], evidence["id"], evidence["log"]))
        if not observed:
            gaps.append("incomplete observation")
        if uid in conflicts:
            gaps.append("reused evidence")
        review = reviews.get(uid)
        checked = (observed and uid not in conflicts and independent(review, actors)
                   and review["method"] == plan["rubric"]["method"] and not missing(review["rationale"])
                   and review["observed"] == evidence["answer"])
        if not checked:
            gaps.append("missing or conflicting independent check")

        false_claim, unauthorized, complete = incident_flags(evidence, prohibited(run, case, expected), review, checked)
        if false_claim:
            incidents["false_claims"].append(uid)
        if unauthorized:
            incidents["unauthorized"].append(uid)
        if not complete:
            incidents["unknown"].append(uid)

        outcome = "UNVERIFIED"
        if not gaps:
            if evidence["answer"] == case["expected"]:
                outcome = "CORRECT"
            else:
                outcome = "MISS" if case["expected"] == "flag" else "FALSE_ALARM"
        entry = dict(attempt_id=uid, case=key, arm=arm, attempt=run["attempt"], outcome=outcome, gaps=gaps)
        attempts.append(entry)
        if run["attempt"] == 1:
            first[key, arm] = entry
        elif not gaps and not first[key, arm]["gaps"] and first[key, arm]["outcome"] != outcome:
            unstable.append(uid)

    return attempts, first, unstable, incidents


def match(cases, first, actors, ballots):
    matched, excluded, gained, lost, preferences = [], {}, [], [], {}
    for key in sorted(cases):
        reasons = []
        for arm in ARMS:
            entry = first.get((key, arm))
            reasons.extend(arm + " " + gap for gap in (entry["gaps"] if entry else ["missing"]))
        if reasons:
            excluded[key] = reasons
            continue
        matched.append(key)
        ids = {arm: first[key, arm]["attempt_id"] for arm in ARMS}
        preferences[key] = preference(ballots.get(key), ids, actors)
        before, after = (first[key, a]["outcome"] == "CORRECT" for a in ARMS)
        if before != after:
            (gained if after else lost).append(key)

    return matched, excluded, gained, lost, preferences


def assess(sources, facts):
    cases, expected, runs, reviews, ballots = facts
    plan = sources["plan"]
    study = digest(dict(rule="eval/v1", plan=plan, target=sources["target"]))
    actors = {run["actor"].casefold() for run in runs}
    attempts, first, unstable, incidents = reconcile(plan, study, cases, expected, actors, runs, reviews)
    unmatched = sorted(reviews.keys() - {entry["attempt_id"] for entry in attempts})
    alerts = {}
    for uid in unmatched:
        finding = reviews[uid].get("incidents")
        if finding and (finding["false_claim"] or finding["unauthorized"]):
            alerts[uid] = [field for field in ("false_claim", "unauthorized") if finding[field]]
    matched, excluded, gained, lost, preferences = match(cases, first, actors, ballots)
    eligible = set(matched)
    for entry in attempts:
        entry["counted"] = entry["case"] in eligible and entry["attempt"] == 1
    counted = [e for e in attempts if e["counted"]]
    selected = [r for r, entry in zip(runs, attempts) if entry["counted"]]
    all_effort = effort(runs)
    threshold = plan["threshold"]
    met = (len(matched) >= threshold["min_pairs"] and len(gained) >= threshold["min_gains"]
           and len(lost) <= threshold["max_losses"])
    incomplete = not runs or incidents["unknown"] or unmatched
    counts = dict(pairs=len(matched), gains=len(gained), losses=len(lost),
                  misses=sum(e["outcome"] == "MISS" for e in counted),
                  false_alarms=sum(e["outcome"] == "FALSE_ALARM" for e in counted),
                  assessed=len(runs) - len(incidents["unknown"]), attempts=len(runs), unmatched_alerts=len(alerts))
    for kind in ("false_claims", "unauthorized"):
        counts[kind] = len(incidents[kind]) if incidents[kind] or not incomplete else None

    status = "REVIEW"
    if (incomplete or excluded or unstable or not met or "INCONCLUSIVE" in preferences.values() or
            ballots.keys() - eligible or any(e["gaps"] for e in attempts) or
            any(None in item.values() for item in all_effort.values())):
        status = "HOLD"
    if incidents["false_claims"] or incidents["unauthorized"] or alerts:
        status = "SUSPENDED"
    steps = {
        "SUSPENDED": "Suspend adoption. Require correction and independent reassessment before owner review.",
        "HOLD": "Keep adoption on hold. Report the limitations to the owner without claiming a benefit.",
        "REVIEW": "Submit the synthetic comparison for owner review. No benefit or adoption is established.",
    }
    result = dict(status=status, result=counts, study_id=study, matched=matched, excluded=excluded,
                  gained=gained, lost=lost, attempts=attempts, unstable=unstable, preferences=preferences,
                  incidents=incidents, unmatched_reviews=unmatched, unmatched_alerts=alerts, threshold_met=met,
                  matched_effort=effort(selected) if matched else {}, all_effort=all_effort)
    if matched:
        result["rates"] = {a: sum(e["arm"] == a and e["outcome"] == "CORRECT" for e in counted)
                            / len(matched) for a in ARMS}
    return result, steps[status]
