"""Test one existing claim against a separate, same-target observation."""
import re

from current import missing, observation_key
from evidence import digest, identifier, record, require, text
from findings import location

ROLES = ("agreement", "finding", "source", "observations")
CONDITIONS = ("target_id", "criterion", "input", "method")
OPTIONAL = ("environment", "artifact")


def fingerprint(value):
    require(re.fullmatch("[a-f0-9]{64}", text(value, "digest")), "invalid digest")


def conditions(row):
    fingerprint(row["target_id"])
    identifier(row["criterion"])
    for key in OPTIONAL:
        if row.get(key) is not None:
            identifier(row[key])
    for key in ("input", "method"):
        text(row[key], key)


def validate_record(row, *, attempt=None):
    fields = ["actor", "context", "kind", "run", "locator", "capture"]
    if attempt is None:
        record(row, fields)
        require(row["kind"] in ("report", "direct"), "invalid source")
    else:
        record(row, [*fields, "attempt"])
        require(type(row["attempt"]) is int and row["attempt"] == attempt, "keep attempts in order")
        require(row["kind"] in ("review", "direct"), "invalid observation")
    for key in ("actor", "run"):
        identifier(row[key])
    require(row["context"] in ("fresh", "same", "unknown"), "invalid context")
    require(location(row["locator"]), "invalid evidence location")
    capture = record(row["capture"], [*CONDITIONS, "observation_id", "location", "actual", "log"], OPTIONAL)
    conditions(capture)
    identifier(capture["observation_id"])
    require(location(capture["location"]), "invalid source location")
    text(capture["actual"], "actual")
    require(isinstance(capture["log"], list), "expected log lines")
    for line in capture["log"]:
        text(line, "log line")


def validate(sources):
    record(sources, ["request", "target", *ROLES])
    require(sources["target"]["type"] == "code", "supply the code candidate")
    agreement = record(sources["agreement"], [*CONDITIONS, "expected"], OPTIONAL)
    conditions(agreement)
    text(agreement["expected"], "expected")
    issue = record(sources["finding"], ["id", "author", "implementer", "severity", "criterion",
                                        "location", "related", "impact", "violation", "agreement_id", "source_id"])
    for key in ("author", "implementer", "criterion", "id"):
        identifier(issue[key])
    for key in ("impact", "violation"):
        text(issue[key], key)
    for key in ("agreement_id", "source_id"):
        fingerprint(issue[key])
    require(issue["severity"] in ("low", "medium", "high", "critical"), "unknown severity")
    require(isinstance(issue["related"], list), "supply original locations")
    locations = [dict(id=issue["id"], location=issue["location"]), *issue["related"]]
    seen = set()
    for item in locations:
        record(item, ["id", "location"])
        key = identifier(item["id"])
        require(not missing(key) and key not in seen and location(item["location"]), "ambiguous finding")
        seen.add(key)
    validate_record(sources["source"])
    rows = record(sources["observations"], ["attempts"])["attempts"]
    require(isinstance(rows, list), "expected attempts")
    for index, row in enumerate(rows, 1):
        validate_record(row, attempt=index)
    return locations


def gaps_for(row, issue, agreement):
    facts = row["capture"]
    gaps = []
    for key in (*CONDITIONS, *OPTIONAL):
        if missing(agreement.get(key) or "") or missing(facts.get(key) or ""):
            gaps.append("missing " + key)
        elif facts[key] != agreement[key]:
            gaps.append("different " + key)
    if facts["location"] != issue["location"]:
        gaps.append("different location")
    line = int(row["locator"].rsplit("#L", 1)[1])
    if line > len(facts["log"]) or facts["log"][line - 1] != facts["actual"]:
        gaps.append("unsupported evidence line")
    if any(missing(value) for value in (row["actor"], row["run"], facts["observation_id"], facts["actual"])):
        gaps.append("incomplete observation")
    return gaps


def reconcile_evidence(original, rows, issue, agreement):
    """Reconcile every attribution before relying on the source or the first witness."""
    seen, attributions = {}, set()
    logs, duplicates, conflicts = [], [], set()
    for index, row in enumerate([original, *rows]):
        capture = row["capture"]
        lines = [observation_key(line, case_sensitive=True) for line in capture["log"]]
        for outcome in (issue["violation"], agreement["expected"]):
            if capture["actual"] != outcome and observation_key(outcome, case_sensitive=True) in lines:
                conflicts.add("conflicting outcomes in one log")

        # Keep line boundaries. Quoting a complete log between new headers and footers
        # adds no support. Independent probes may still share the same result line.
        log = "\n" + "\n".join(observation_key(line) for line in lines) + "\n"
        path, line = row["locator"].rsplit("#L", 1)
        # Placeholders do not identify an observation. Their absence still
        # prevents confirmation or clearing a report in gaps_for().
        identity = {"run": row["run"], "observation": capture["observation_id"]}
        keys = {key: value for key, value in identity.items() if not missing(value)}
        has_log = any(not missing(value) for value in lines)
        # Only a different path and submission number can denote a harmless later copy.
        attribution = (row["actor"], row["context"], row["kind"], row["run"], line, digest(capture))
        if index > 1 and (keys or has_log) and attribution in attributions:
            duplicates.append(row["attempt"])
        elif has_log and any(log in earlier or earlier in log for earlier in logs):
            conflicts.add("reused log")
        attributions.add(attribution)
        keys["path"] = path
        if has_log:
            keys["log"] = log
            if index < 2:
                logs.append(log)
        for field, value in keys.items():
            key = (field, value.casefold())
            if key in seen and (index == 1 or seen[key] != attribution):
                conflicts.add("conflicting or reused evidence")
            seen.setdefault(key, attribution)
    return sorted(conflicts), duplicates


def assess(sources, locations):
    issue, original, agreement = sources["finding"], sources["source"], sources["agreement"]
    rows = sources["observations"]["attempts"]
    gaps = gaps_for(original, issue, agreement)
    if (agreement["target_id"] != digest(sources["target"]) or issue["criterion"] != agreement["criterion"]
            or issue["agreement_id"] != digest(agreement) or issue["source_id"] != digest(original)):
        gaps.append("different target, agreement or source")
    if (issue["violation"] != original["capture"]["actual"] or issue["violation"] == agreement["expected"]
            or any(missing(v) for v in (issue["id"], issue["impact"], issue["violation"], agreement["expected"]))):
        gaps.append("unsupported violation")
    author, worker = issue["author"].casefold(), issue["implementer"].casefold()
    if missing(author) or missing(worker) or author == worker:
        gaps.append("unknown or self-reviewed claim")

    status = "UNCONFIRMED"
    conflicts, duplicates = reconcile_evidence(original, rows, issue, agreement)
    gaps.extend(conflicts)
    result = dict(locations=locations, gaps=gaps, duplicates=duplicates, retries=max(0, len(rows) - 1 - len(duplicates)))
    if not rows:
        gaps.append("missing independent observation")
    else:
        first = rows[0]
        gaps.extend(gaps_for(first, issue, agreement))
        if (first["kind"] != "direct" or first["context"] != "fresh" or
                first["actor"].casefold() in (author, worker, original["actor"].casefold())):
            gaps.append("no independent reproduction")
        actual = first["capture"]["actual"]
        if not gaps:
            if actual == issue["violation"]:
                status = "REPRODUCED"
            elif actual == agreement["expected"] and original["kind"] == "report":
                # A retry cannot overturn a reproduced failure. To rule a report
                # out, every claimed pass must agree with its capture and scope.
                for retry in rows[1:]:
                    gaps.extend(gaps_for(retry, issue, agreement))
                    if retry["capture"]["actual"] != actual:
                        gaps.append("conflicting evidence or different outcome")
                if not gaps:
                    status = "RULED_OUT"
                    result.update(conditions=agreement, contrary=first["locator"])
            else:
                gaps.append("conflicting evidence or different outcome")

    steps = {
        "REPRODUCED": "Preserve the failure. Require separate review and authorization before any repair.",
        "UNCONFIRMED": "Obtain independent evidence on the exact target. Keep the review question open.",
        "RULED_OUT": "Report the contrary evidence only under these conditions. Leave thread decisions to review.",
    }
    hold = issue["severity"] != "low" and status != "RULED_OUT"
    prefix = "Hold acceptance and merge for this risk. " if hold else ""
    return dict(result, status=status, hold=hold), prefix + steps[status]
