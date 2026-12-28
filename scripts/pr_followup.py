"""Assess saved PR evidence. No policy lookup, comment, review submission or delivery."""
from collections import Counter

from evidence import RESULT_PRIORITY, identifier, record, repo, require, revision
from findings import check, finding, location
from github_events import number


CHECK_STATES = ("success", "failure", "pending", "cancelled", "timed_out", "skipped",
                "neutral", "action_required", "stale")
REVIEW_STATES = ("APPROVED", "CHANGES_REQUESTED", "COMMENTED", "PENDING", "DISMISSED")
GROUPS = ("checks", "reviews", "threads")


def requirements(names):
    require(isinstance(names, list), "supply a list of required check IDs")
    keys = [identifier(name) for name in names]
    require(len(keys) == len(set(keys)), "duplicate required check")
    return sorted(keys)


def entry(kind, raw):
    """Keep only the typed fields needed for replay. Never forward bodies or URLs."""
    if kind == "threads":
        record(raw, ["id", "review", "resolved", "outdated"], ["location", "body", "url"])
        require(type(raw["resolved"]) is bool and type(raw["outdated"]) is bool, "invalid thread state")
        row = dict(id=identifier(raw["id"]), review=number(raw["review"]),
                   resolved=raw["resolved"], outdated=raw["outdated"])
        if "location" in raw:
            require(location(raw["location"]), "invalid thread location")
            row["location"] = raw["location"]
        return row
    fields = ["id", "revision", "base", "state"]
    if kind == "checks":
        fields.append("name")
    record(raw, fields, ["body", "url"])
    require(raw["state"] in (CHECK_STATES if kind == "checks" else REVIEW_STATES), "unknown PR evidence state")
    row = dict(id=number(raw["id"]), revision=revision(raw["revision"]),
               base=revision(raw["base"]), state=raw["state"])
    if kind == "checks":
        row["name"] = identifier(raw["name"])
    return row


def snapshot(data):
    record(data, ["repository", "pr", "revision", "base"], GROUPS)
    result = dict(repository=repo(data["repository"]), pr=number(data["pr"]),
                  revision=revision(data["revision"]), base=revision(data["base"]))
    for kind in GROUPS:
        if kind not in data:
            continue
        page = record(data[kind], ["total_count", "items"])
        total, items = page["total_count"], page["items"]
        require(isinstance(items, list) and type(total) is int and total >= len(items),
                "invalid PR evidence count")
        rows = [entry(kind, item) for item in items]
        require(len({row["id"] for row in rows}) == len(rows), "duplicate PR evidence ID")
        result[kind] = dict(total_count=total, items=rows)
    return result


def current(item, source):
    return all(item[key] == source[key] for key in ("revision", "base"))


def page(source, kind):
    data = (source["follow_up"] or {}).get(kind)
    if data is None:
        return [], [f"Missing {kind} snapshot"]
    rows, count = data["items"], data["total_count"]
    gap = [] if len(rows) == count else [f"partial {kind} snapshot ({len(rows)} of {count})"]
    return rows, gap


def check_runs(source):
    rows, gaps = page(source, "checks")
    expected = source["required_checks"]
    counts = Counter()
    failed, passed, stale = [], [], []
    for row in rows:
        key = row["name"]
        label = f"{key} #{row['id']} {row['state']}"
        if not current(row, source):
            stale.append("stale check " + label)
            continue
        counts[key] += 1
        if row["state"] in ("failure", "timed_out"):
            failed.append(label)
        elif row["state"] == "success":
            passed.append(label)
        else:
            gaps.append(label)
    if not expected:
        gaps.append("No independent required checks supplied")
    gaps.extend(f"Missing {key}" for key in expected if not counts[key])
    gaps.extend(f"Multiple current results for {key}" for key in sorted(counts) if counts[key] > 1)
    status = "FAIL" if failed else "NOT_VERIFIED" if gaps else "PASS"
    step = (f"Inspect the saved log for {failed[0]} on this head and base." if failed else
            "Check the required list and locate the missing or inconclusive results for this head and base.")
    return status, failed + gaps + stale + passed, step


def review_states(source):
    rows, gaps = page(source, "reviews")
    requested, approvals, other = [], [], []
    for row in rows:
        label = f"review #{row['id']} {row['state']}"
        if not current(row, source):
            changed = " and ".join(name for name, key in (("head", "revision"), ("base", "base"))
                                   if row[key] != source[key])
            other.append(f"stale {label} ({changed} changed)")
        elif row["state"] == "CHANGES_REQUESTED":
            requested.append(label)
        elif row["state"] == "APPROVED":
            approvals.append(label)
        elif row["state"] == "PENDING":
            gaps.append(label)
        else:
            other.append(label)
    if not approvals and not requested:
        gaps.append("No current approval observed")
    status = "BLOCKED" if requested else "NOT_VERIFIED" if gaps else "PASS"
    step = (f"Compare {requested[0]} with the saved diff and its unresolved findings." if requested else
            "Locate the current review disposition for this exact head and base.")
    return status, requested + gaps + other + approvals, step


def thread_states(source):
    rows, gaps = page(source, "threads")
    reviews, _ = page(source, "reviews")
    known = {review["id"] for review in reviews}
    opened = []
    for row in rows:
        label = f"thread {row['id']}"
        if row["review"] not in known:
            gaps.append(f"{label} lacks review #{row['review']}")
        if not row["resolved"]:
            origin = f"review #{row['review']}"
            if row["outdated"]:
                origin += ", outdated line"
            if "location" in row:
                origin += ", " + row["location"]
            opened.append(f"{label} ({origin})")
    status = "BLOCKED" if opened else "NOT_VERIFIED" if gaps else "PASS"
    step = (f"Compare {opened[0]} with the current diff and saved resolution evidence." if opened else
            "Locate the complete thread list and its linked reviews.")
    notes = ["Open " + label for label in opened] + gaps
    return status, notes or ["No unresolved threads in this snapshot"], step


def review(source):
    """A successful assessment covers snapshot evidence only, never permission."""
    groups = (
        ("threads", "Account for unresolved findings", thread_states,
         "Outdated lines can still have open findings."),
        ("reviews", "Find a current disposition for this head and base", review_states,
         "Review states do not prove independence or grant authority."),
        ("checks", "Match the caller's required checks to current results", check_runs,
         "Head checks cannot establish behavior after integration."),
    )
    checks, ranked = [], []
    for kind, expected, summarize, caveat in groups:
        state, notes, step = summarize(source)
        observation = ", ".join(notes) + "."
        evidence = f"PR #{source['pr']} · follow_up.{kind}"
        checks.append(check(kind, expected, observation, "Reconcile the saved " + kind, evidence, state))
        fact = finding(f"PR #{source['pr']} · {observation}", evidence, caveat)
        ranked.append((state, fact, step))
    ranked.sort(key=lambda item: RESULT_PRIORITY.index(item[0]))
    step = ranked[0][2] if ranked[0][0] != "PASS" else (
        "Inspect the saved diff against the agreed criteria and confirm review scope independently.")
    return checks, [item[1] for item in ranked], step
