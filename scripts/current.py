"""Compare reported outcomes with independently supplied builds and structured attempts."""
from collections import defaultdict
import os
from pathlib import Path
import re
import stat
import sys
import unicodedata

from evidence import MISSING_PROOF, assessment, identifier, record, require, template, text
from findings import location
from handoff import verification
from pilot import MAX_BYTES, parse, serialize

PROOF = ("method", "observation", "evidence")
CLAIM = ("id", "environment", "source", "result", *PROOF)


def read_input(path):
    """Open only a named regular file, without following links in any component."""
    path = Path(path)
    require(path.name and ".." not in path.parts, "invalid path")
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    parent = os.open(path.anchor or ".", flags | os.O_DIRECTORY)
    try:
        for name in path.parts[1 if path.anchor else 0:-1]:
            child = os.open(name, flags | os.O_DIRECTORY, dir_fd=parent)
            os.close(parent)
            parent = child
        before = os.stat(path.name, dir_fd=parent, follow_symlinks=False)
        require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and before.st_size <= MAX_BYTES,
                "use an ordinary file")
        with os.fdopen(os.open(path.name, flags, dir_fd=parent), "rb") as stream:
            require(os.path.samestat(before, os.fstat(stream.fileno())), "file changed")
            data = stream.read(MAX_BYTES + 1)
            after = os.fstat(stream.fileno())
            require(len(data) == before.st_size and before.st_ctime_ns == after.st_ctime_ns,
                    "file changed")
    finally:
        os.close(parent)
    return parse(data.decode("utf-8"))


def observation_key(value, *, case_sensitive=False):
    """Detect equivalent copies without rewriting raw inputs or their digests."""
    if not case_sensitive:
        # Order combining marks before folding can turn a mark into a letter.
        value = unicodedata.normalize("NFD", value).casefold()
    return " ".join(unicodedata.normalize("NFC", value).split())


def decoration(char):
    return not char.isalnum() or "APOSTROPHE" in unicodedata.name(char, "")


def missing(value):
    normalized = " ".join(unicodedata.normalize("NFKC", value).casefold().split())
    # Ignore decorative punctuation around a sentinel, including Unicode paired quotes.
    start, end = 0, len(normalized)
    while start < end and decoration(normalized[start]):
        start += 1
    while end > start and decoration(normalized[end - 1]):
        end -= 1
    normalized = normalized[start:end]
    return not normalized or normalized in MISSING_PROOF


def validate_proof(row):
    for field in PROOF:
        if row[field] != "":
            text(row[field], field)
    locator = row["evidence"]
    if not location(locator):
        # A path ending in a sentinel is still a path. Allow only the slash in N/A.
        marker = unicodedata.normalize("NFKC", locator).casefold().replace("n/a", "")
        require(missing(locator) and not set(marker) & set("/\\:"), "use a relative line locator")


def index_attempts(log, criteria):
    record(log, ["attempts"])
    require(isinstance(log["attempts"], list), "expected attempts")
    groups = defaultdict(list)
    identities, locations = {}, {}
    conflicts = set()
    for index, row in enumerate(log["attempts"], 1):
        record(row, [*CLAIM, "plan_id", "artifact", "observation_id"])
        key = identifier(row["id"])
        require(key in criteria, "unknown criterion")
        identifier(row["environment"])
        require(row["result"] in ("PASS", "FAIL") and row["source"] in ("direct", "external", "owner"),
                "invalid attempt")
        require(re.fullmatch("[a-f0-9]{64}", text(row["plan_id"], "plan")), "invalid plan")
        validate_proof(row)
        for field in ("artifact", "observation_id"):
            if row[field] != "":
                text(row[field], field)
                if not missing(row[field]):
                    identifier(row[field])
        groups[key].append((index, row))
        uid, locator = row["observation_id"], row["evidence"]
        if not missing(uid):
            facts = {k: v for k, v in row.items() if k != "evidence"}
            if identities.setdefault(uid, facts) != facts:
                conflicts.add(uid)
        if not missing(locator):
            _, previous = locations.setdefault(locator, (key, uid))
            if previous != uid:
                conflicts.update((previous, uid))
    return groups, locations, conflicts


def reconcile(claim, plan_id, artifact, entries, locations, conflicts, *, incomplete):
    """Inspect all attempts before considering the report's chosen locator."""
    attempts, excluded, seen = [], [], set()
    mismatch = conflict = matched = possible_failure = False
    contradicted = False
    for index, row in entries:
        uid = row["observation_id"]
        if (claim["result"] in ("PASS", "FAIL") and not missing(claim["evidence"])
                and row["evidence"] == claim["evidence"]):
            contradicted |= any(claim[k] != row[k] and not missing(claim[k]) and not missing(row[k])
                                for k in CLAIM)
        if uid in conflicts:
            conflict = True
            reason = "conflicting identity"
        elif row["plan_id"] != plan_id or (
                not missing(claim["environment"]) and not missing(row["environment"])
                and row["environment"] != claim["environment"]):
            mismatch = True
            reason = "different plan or environment"
        elif not missing(artifact) and not missing(row["artifact"]) and row["artifact"] != artifact:
            mismatch = True
            reason = "different artifact"
        elif incomplete:
            reason = "no current target"
        elif any(missing(row[k]) for k in (*PROOF, "artifact", "observation_id", "environment")):
            possible_failure |= row["result"] == "FAIL"
            reason = "incomplete proof"
        else:
            matched |= all(row[k] == claim[k] for k in CLAIM)
            if uid not in seen:
                seen.add(uid)
                attempts.append(dict(index=index, result=row["result"]))
                continue
            reason = "same observation"
        excluded.append(dict(index=index, reason=reason))

    def outcome(result, reason):
        return dict(result=result, reason=reason, attempts=attempts, excluded=excluded)

    if any(a["result"] == "FAIL" for a in attempts):
        if claim["result"] == "PASS" or any(a["result"] == "PASS" for a in attempts):
            return outcome("FAIL", "unresolved failure and pass")
        return outcome("FAIL", "observed failure")
    if conflict:
        return outcome("BLOCKED", "conflicting observation identity or locator")
    if claim["result"] == "BLOCKED":
        return outcome("BLOCKED", "reported prerequisite or environment mismatch")
    if contradicted:
        return outcome("BLOCKED", "contradiction at reported locator")
    if possible_failure and attempts:
        return outcome("BLOCKED", "unresolved possible failure")
    if matched:
        return outcome("PASS", "matching structured observation")
    owner = locations.get(claim["evidence"])
    if mismatch or (owner and owner[0] != claim["id"]):
        return outcome("BLOCKED", "target or locator mismatch")
    if incomplete:
        return outcome("NOT_VERIFIED", "missing criterion, snapshot or artifact")
    if claim["result"] == "NOT_VERIFIED" or any(missing(claim[k]) for k in PROOF):
        return outcome("NOT_VERIFIED", "missing reported proof")
    if attempts:
        return outcome("BLOCKED", "locator or reported facts disagree")
    return outcome("NOT_VERIFIED", "missing observation")


def assess(plan, report, builds, log):
    # v2 can diagnose a stale target without examining any submitted row.
    require(isinstance(report.get("checks"), list), "invalid report")
    for row in report["checks"]:
        validate_proof(record(row, CLAIM))
    saved = verification(plan, report)
    if saved["checks"]:
        history = dict(reported=saved["assessment"], result_id=saved["result_id"])
        claims = saved["checks"]
    else:
        # A stale submission cannot support success or suppress independently current failures.
        history = dict(reported="STALE")
        claims = [dict(row, expected=criterion["expected"], result="BLOCKED")
                  for row, criterion in zip(template(plan)["checks"], plan["criteria"])]
    criteria = {row["id"] for row in claims}
    record(builds, ["plan_id", "artifacts"])
    artifacts = builds["artifacts"]
    require(isinstance(artifacts, dict) and artifacts.keys() <= criteria, "invalid build list")
    groups, locations, conflicts = index_attempts(log, criteria)
    mismatch = builds["plan_id"] != saved["plan_id"]
    snapshot_missing = "snapshot" in plan and missing(plan["snapshot"])
    checks = []
    for claim in claims:
        key = claim["id"]
        artifact = artifacts.get(key, "")
        require(isinstance(artifact, str) and len(artifact) <= 100, "invalid artifact")
        incomplete = any(missing(claim[k]) for k in ("id", "environment", "expected"))
        if not missing(artifact):
            identifier(artifact)
        if mismatch:
            check = dict(result="BLOCKED", reason="plan mismatch",
                         attempts=[], excluded=[dict(index=i, reason="no current target") for i, _ in groups[key]])
        else:
            check = reconcile(claim, saved["plan_id"], artifact, groups[key], locations, conflicts,
                              incomplete=incomplete or snapshot_missing or missing(artifact))
        checks.append(check)
    return dict(**history, synthetic=plan.get("synthetic", False),
                checks=checks, status=assessment(checks),
                boundary="Structured evidence only. Inspect originals and build identity. No authority transfers.")


def main(args):
    if args == ["--help"]:
        print("current.py PLAN REPORT BUILDS ATTEMPTS")
        return 0
    try:
        require(len(args) == 4 and os.name == "posix", "expected four POSIX inputs")
        result = assess(*(read_input(path) for path in args))
        print(serialize(result))
        return 0 if result["status"] == "PASS" else 1
    except (ValueError, OSError, RecursionError):
        print("Invalid or inaccessible input. Supply plan, report, builds and attempts as regular JSON files.",
              file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
