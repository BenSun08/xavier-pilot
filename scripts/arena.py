"""Compare supplied alternatives on a common basis before considering blind judgments."""
from collections import Counter, defaultdict
import re

from current import missing, observation_key
from evidence import digest, identifier, record, require, text
from findings import location

ROLES = ("basis", "patches", "evidence", "judgments")
COSTS = ("minutes", "cents")


def label(value):
    require(isinstance(value, str) and re.fullmatch("[A-Z]", value), "expected an anonymous label")
    return value


def labels(values):
    require(isinstance(values, list) and len({label(v) for v in values}) == len(values), "ambiguous labels")
    return values


def fingerprint(value):
    require(re.fullmatch("[0-9a-f]{64}", text(value, "digest")), "expected a digest")


def proposals(sources):
    target = sources["target"]
    design = target["type"] == "design"
    required = ["request", "target", "basis", "evidence", "judgments"]
    record(sources, required if design else [*required, "patches"])
    items = target if design else record(sources["patches"], ["candidates"])
    candidates = items["candidates"]
    require(isinstance(candidates, list) and candidates, "supply candidates")
    start = {k: v for k, v in target.items() if k != "candidates"}
    ids, contents = {}, set()
    for item in candidates:
        record(item, ["id", "content"])
        key = label(item["id"])
        content = text(item["content"], "proposal", 10000)
        require(key not in ids and not missing(content) and content.strip() not in contents,
                "supply distinct candidates")
        contents.add(content.strip())
        ids[key] = digest(dict(start=start, content=content))
    return ids


def validate(sources):
    ids = proposals(sources)
    basis = record(sources["basis"], ["source", "behavior", "constraints", "method", "environment",
                                      *COSTS, "unknown", "cheapest_check"])
    methods = ("design-walkthrough",) if sources["target"]["type"] == "design" else ("code-inspection", "code-test")
    require(basis["method"] in methods, "unexpected comparison method")
    for field in ("source", "environment", "behavior", "unknown", "cheapest_check"):
        require(not missing(text(basis[field], field)), "incomplete comparison basis")
    for key in COSTS:
        require(type(basis[key]) is int and basis[key] >= 0, "invalid ceiling")
    required = set()
    require(isinstance(basis["constraints"], list) and basis["constraints"], "missing hard constraints")
    for item in basis["constraints"]:
        record(item, ["id", "check"])
        key = identifier(item["id"])
        require(not missing(key) and key not in required and not missing(text(item["check"], "check")),
                "ambiguous constraint")
        required.add(key)

    evidence = record(sources["evidence"], ["rows", "hybrids"])
    require(isinstance(evidence["hybrids"], list), "expected hybrid lineage")
    positions = {key: index for index, key in enumerate(ids)}
    hybrids = {}
    for item in evidence["hybrids"]:
        record(item, ["id", "parents"])
        key, parents = label(item["id"]), labels(item["parents"])
        require(key in ids and key not in hybrids and len(parents) >= 2
                and all(p in positions and positions[p] < positions[key] for p in parents),
                "a hybrid must follow its parents")
        hybrids[key] = parents

    rows = {}
    require(isinstance(evidence["rows"], list), "expected evidence")
    for row in evidence["rows"]:
        record(row, ["candidate", "candidate_id", "basis_id", "method", "environment", *COSTS, "checks"])
        key = label(row["candidate"])
        require(key not in rows, "duplicate evaluation")
        rows[key] = row
        fingerprint(row["candidate_id"])
        fingerprint(row["basis_id"])
        for field in ("method", "environment"):
            text(row[field], field)
        for field in COSTS:
            value = row[field]
            require(value is None or type(value) is int and value >= 0, "invalid cost")
        seen = set()
        require(isinstance(row["checks"], list), "expected checks")
        for check in row["checks"]:
            record(check, ["criterion", "outcome", "observation", "locator"])
            key = identifier(check["criterion"])
            require(key not in seen, "duplicate check")
            seen.add(key)
            require(check["outcome"] in ("PASS", "FAIL", "NOT_VERIFIED", "BLOCKED"), "unknown outcome")
            if check["observation"] is not None:
                text(check["observation"], "observation")
            require(check["locator"] is None or location(check["locator"]), "invalid evidence locator")

    reviews = record(sources["judgments"], ["reviews"])["reviews"]
    require(isinstance(reviews, list), "expected reviews")
    for review in reviews:
        record(review, ["comparison_id", "author", "blinded", "order", "preference", "rationale", "contrary", "limits"])
        fingerprint(review["comparison_id"])
        identifier(review["author"])
        require(type(review["blinded"]) is bool, "expected blinding status")
        labels(review["order"])
        if review["preference"] is not None:
            label(review["preference"])
        for field in ("rationale", "contrary", "limits"):
            text(review[field], field)
    return ids, required, rows, hybrids


def reused_checks(rows, hybrids):
    """One source line or observation cannot stand in for two checks."""
    uses = defaultdict(Counter)
    for key, row in rows.items():
        for check in row["checks"]:
            detail = check["observation"] or ""
            if not missing(detail):
                uses["detail", observation_key(detail)][key] += 1
            if check["locator"]:
                uses["line", check["locator"].casefold()][key] += 1
    # Preserve the parent's own evidence when a hybrid copies it. Without
    # lineage we cannot tell which candidate owns a shared record.
    reused = set()
    for owners in uses.values():
        for key, count in owners.items():
            if count > 1 or any(key not in hybrids.get(other, ()) for other in owners if other != key):
                reused.add(key)
    return reused


def exclusions(ids, basis, required, rows, hybrids):
    reasons = defaultdict(list)
    reused = reused_checks(rows, hybrids)
    basis_id = digest(basis)
    for key, identity in ids.items():
        if key not in rows:
            reasons[key].append("missing evaluation")
            continue
        row = rows[key]
        if row["candidate_id"] != identity:
            reasons[key].append("different candidate or start")
        if row["basis_id"] != basis_id:
            reasons[key].append("different basis")
        for field in ("method", "environment"):
            if row[field] != basis[field]:
                reasons[key].append("different " + field)
        for field in COSTS:
            if row[field] is None:
                reasons[key].append("unknown " + field)
            elif row[field] > basis[field]:
                reasons[key].append("exceeded " + field)
        checks = {c["criterion"]: c for c in row["checks"]}
        if checks.keys() - required:
            reasons[key].append("unplanned checks")
        for criterion in sorted(required):
            check = checks.get(criterion)
            if check is None:
                reasons[key].append("missing " + criterion)
                continue
            if check["outcome"] != "PASS":
                reasons[key].append(criterion + " " + check["outcome"])
            if not check["locator"] or missing(check["observation"] or ""):
                reasons[key].append("incomplete evidence for " + criterion)
        if key in reused:
            reasons[key].append("shared evidence")
    return dict(reasons)


def assess(sources, facts):
    ids, required, rows, hybrids = facts
    excluded = exclusions(ids, sources["basis"], required, rows, hybrids)
    eligible = [key for key in ids if key not in excluded]
    comparison_id = digest({k: v for k, v in sources.items() if k != "judgments"})
    gaps, votes = [], set()
    if rows.keys() - ids.keys():
        gaps.append("unmatched evidence")
    if len(eligible) < 2:
        gaps.append("fewer than two eligible candidates")
    for review in sources["judgments"]["reviews"]:
        if review["comparison_id"] != comparison_id:
            gaps.append("stale judgment")
        if not review["blinded"] or set(review["order"]) != set(eligible):
            gaps.append("incomparable judgment")
        if any(missing(review[k]) for k in ("author", "rationale", "contrary", "limits")):
            gaps.append("incomplete judgment")
        if review["preference"] not in eligible:
            gaps.append("no eligible preference")
        else:
            votes.add(review["preference"])
    if not votes:
        gaps.append("no preference")
    if len(votes) > 1:
        gaps.append("disagreement")
    status = "CRITIQUE_ONLY" if len(ids) == 1 else ("OPEN" if gaps else "RECOMMEND")
    steps = {
        "CRITIQUE_ONLY": "Report the critique and missing evidence. Supply another candidate before choosing.",
        "OPEN": "Keep the choice open. Resolve exclusions or request the smallest distinguishing check.",
        "RECOMMEND": "Report the scoped preference and its limits. Leave the choice and any implementation to the owner.",
    }
    return dict(status=status, result=None if gaps else next(iter(votes)), candidate_ids=ids,
                basis_id=digest(sources["basis"]), comparison_id=comparison_id,
                eligible=eligible, excluded=excluded, gaps=gaps), steps[status]
