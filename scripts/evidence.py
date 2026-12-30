"""Reconcile an independent acceptance plan with supplied observations, offline."""
import hashlib
import json
import ntpath
import posixpath
import re

RESULT_PRIORITY = ("FAIL", "BLOCKED", "NOT_VERIFIED", "PASS")
MISSING_PROOF = {"-", "?", "n/a", "na", "none", "null", "tbd", "unknown", "unavailable",
                 "missing", "not applicable", "not provided", "not verified", "not_verified",
                 "unverified", "not-verified", "notverified", "unset", "unspecified", "pending",
                 "未知", "待定", "无", "不适用"}


def canonical(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(data):
    return hashlib.sha256(canonical(data).encode()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def record(value, required, optional=()):
    require(isinstance(value, dict) and set(required) <= value.keys() <= set(required) | set(optional),
            "expected fields " + ", ".join(required))
    return value


def text(value, field, limit=500):
    require(isinstance(value, str) and value.strip() and len(value) <= limit and value.isprintable(),
            "invalid " + field)
    return value


def locator_key(value):
    """Compare file references lexically, without opening paths or rewriting the supplied evidence."""
    value = value.strip()
    path, marker, fragment = value.partition("#")
    if re.match(r"^[A-Za-z]:[\\/]", path):
        return ntpath.normcase(ntpath.normpath(path)) + marker + fragment
    if not path or "://" in path:
        return value
    return posixpath.normpath(path.replace("\\", "/")) + marker + fragment


def identifier(value):
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", text(value, "id", 100)), "invalid id")
    return value


def repo(value):
    parts = text(value, "repository", 160).split("/")
    require(len(parts) == 2 and all(identifier(part) for part in parts), "expected owner/repo")
    return value.lower()


def revision(value):
    require(re.fullmatch(r"[0-9a-fA-F]{40}(?:[0-9a-fA-F]{24})?", text(value, "revision"))
            and value.strip("0"), "expected a nonzero full Git revision")
    return value.lower()


def target(data):
    info = {"repository": repo(data.get("repository")), "revision": revision(data.get("revision"))}
    if "snapshot" in data:
        info["snapshot"] = identifier(data["snapshot"])
    return info


def workspace(changes, snapshot):
    if changes is not None:
        require(isinstance(changes, list), "expected a list of changed paths")
        for path in changes:
            require(isinstance(path, str) and len(path) <= 200 and
                    re.fullmatch(r"[\w./-]+", path, re.ASCII)
                    and not set(path.split("/")) & {"", ".", ".."}, "invalid changed path")
        require(len(set(changes)) == len(changes), "duplicate changed path")
        changes = sorted(changes)
    require(bool(changes) == (snapshot is not None), "identify dirty work with changes and snapshot")
    return {"changes": changes, "snapshot": identifier(snapshot) if snapshot is not None else None}


def handoff(workflow, scope, status, next_action, *, gaps=(), **facts):
    return {"version": 1, "workflow": workflow, **scope, "status": status,
            "gaps": list(gaps), "next_action": next_action,
            "boundary": "Advisory only. Recheck scope and evidence. No authority transfers.",
            **facts}


def assessment(checks):
    """All planned checks are required. Never let an absent row make a pass."""
    states = [row["result"] for row in checks]
    require(all(state in RESULT_PRIORITY for state in states), "unexpected result")
    return next((state for state in RESULT_PRIORITY if state in states), "NOT_VERIFIED")


def template(plan):
    record(plan, ["repository", "revision", "changes", "criteria"], ["snapshot", "synthetic"])
    require(type(plan.get("synthetic", False)) is bool, "invalid synthetic flag")
    require(isinstance(plan["changes"], list), "invalid changed paths")
    workspace(plan["changes"], plan.get("snapshot"))
    require(isinstance(plan["criteria"], list) and plan["criteria"], "empty criteria")
    checks = []
    seen = set()
    for item in plan["criteria"]:
        record(item, ["id", "environment", "expected"])
        key = identifier(item["id"])
        require(key not in seen, "duplicate criterion")
        seen.add(key)
        text(item["expected"], "expected behavior")
        checks.append(dict(id=key, environment=identifier(item["environment"]),
                           result="NOT_VERIFIED", method="", observation="", evidence="", source="none"))
    return {**target(plan), "plan_id": digest(plan), "checks": checks}


def observation_fields(item):
    """Validate a report row independently of its membership in any particular plan."""
    environment = identifier(item["environment"])
    result = "NOT_VERIFIED" if item["result"] == "NOT VERIFIED" else item["result"]
    require(result in ("PASS", "FAIL", "BLOCKED", "NOT_VERIFIED"), "unexpected result")
    require(item["source"] in ("none", "direct", "external", "owner"), "unknown source")
    if result != "NOT_VERIFIED" or item["observation"] != "":
        text(item["observation"], "observation")
    if result in ("PASS", "FAIL") or item["method"] != "":
        text(item["method"], "method")
    if result in ("PASS", "FAIL") or item["evidence"] != "":
        text(item["evidence"], "evidence locator")
    if result in ("PASS", "FAIL"):
        require(item["source"] != "none", "missing provenance")
        for field in ("method", "observation", "evidence"):
            normalized = " ".join(item[field].casefold().split())
            require(normalized not in MISSING_PROOF, "missing " + field)
    return environment, result


def verify(plan, report):
    expected = template(plan)
    scope = target(plan)
    record(report, ["repository", "revision", "plan_id", "checks"], ["snapshot"])

    def stale(reason):
        return handoff("verify", scope, "BLOCKED", "Recollect observations for this exact plan.",
                       gaps=[reason], plan_id=expected["plan_id"], checks=[])

    if target(report) != scope or report["plan_id"] != expected["plan_id"]:
        return stale("Repository, revision, snapshot or plan mismatch")
    require(isinstance(report["checks"], list), "checks must be a list")
    rows = {c["id"]: c for c in expected["checks"]}
    seen = set()
    for item in report["checks"]:
        record(item, list(expected["checks"][0]))
        key = identifier(item["id"])
        require(key in rows and key not in seen, "unknown or repeated criterion")
        seen.add(key)
        environment, result = observation_fields(item)
        if environment != rows[key]["environment"]:
            rows[key].update(result="BLOCKED", observation="Wrong environment: " + environment)
        else:
            rows[key] = dict(item, result=result)
    checks = [{**criterion, **rows[criterion["id"]]} for criterion in plan["criteria"]]
    gaps = [c["id"] + " / " + c["environment"] + " / " + c["result"]
            for c in checks if c["result"] != "PASS"]
    actions = {"FAIL": "Investigate failed criteria and preserve the failing evidence.",
               "BLOCKED": "Resolve missing prerequisites before repeating the affected checks.",
               "NOT VERIFIED": "Collect the missing observations on each required environment.",
               "PASS": "Check the evidence and request independent review where required."}
    # Keep the original summary spelling for callers of the v1 helpers.
    status = assessment(checks).replace("_", " ")
    return handoff("verify", scope, status, actions[status], gaps=gaps,
                   plan_id=expected["plan_id"], checks=checks)
