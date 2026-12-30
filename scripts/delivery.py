"""Rehearse saved Ledger delivery decisions. Never contact a provider or perform an action."""
import re
import sys

from current import read_input
from evidence import canonical, record, require, revision
from github_events import number
from pilot import serialize

BOUNDARY = "Synthetic Ledger exercise only. No action taken. Recheck original evidence and live authority."
DESTINATIONS = {"push": "origin/export", "merge": "origin/main"}
LOCAL = {"editor": "PASS", "viewer": "PASS", "restore": "PASS"}
MERGE = {
    "checks": {"access": "PASS", "restore": "PASS"},
    "prior_failures": "accounted",
    "reviews": {scope: "independent-approval" for scope in ("task", "package", "feature")},
    "open": {"critical": 0, "high": 0, "undisposed_medium": 0, "material_gaps": 0},
}


def packet(data, fields):
    record(data, ["synthetic"], [*fields, "note"])
    require(data["synthetic"] is True, "expected synthetic records")


def change_id(change):
    record(change, ["repository", "base", "head", "snapshot"])
    require(change["repository"] == "demo/ledger", "expected Ledger")
    base, head = revision(change["base"]), revision(change["head"])
    require(base != head, "expected a change")
    return base, head, change["snapshot"]


def integration_id(tested, change):
    record(tested, ["pr", "run", "attempt", "revision"])
    commit = revision(tested["revision"])
    require(commit not in change_id(change)[:2], "expected the integration revision")
    return commit, number(tested["pr"]), number(tested["run"]), number(tested["attempt"])


def action_gaps(now, action):
    """Both the original operation and any automatic production effect need coverage."""
    step = now.get(action)
    expected = dict(destination=DESTINATIONS[action], policy="met", recovery="verified", grant="current")
    if action == "merge":
        expected.update(review="current", acceptance="owner-accepted")
    optional = {"trigger", "comprehension"} if action == "merge" else {"trigger"}
    if not isinstance(step, dict) or step.keys() - expected.keys() - optional:
        return ["action"]
    gaps = [key for key, value in expected.items() if step.get(key) != value]
    if action == "merge" and step.get("comprehension") not in ("owner-confirmed", "owner-waived"):
        gaps.append("comprehension")
    trigger = step.get("trigger")
    if trigger == "ledger-live":
        effect = dict(repository="demo/ledger", action=action, target=trigger)
        if now.get("production") not in (dict(effect, basis="explicit"), dict(effect, basis="standing")):
            gaps.append("production")
    elif trigger != "none":
        gaps.append("trigger")
    return gaps


def compare(saved, now, action):
    """Check one checkpoint. The later integration evidence is irrelevant to the earlier push."""
    gaps = action_gaps(now, action)
    stale = False
    try:
        original = change_id(saved.get("change"))
        current = change_id(now.get("change"))
    except ValueError:
        gaps.append("change")
    else:
        stale = original != current
        if stale or current[2] is not None:
            gaps.append("change")
    if saved.get("local") != LOCAL:
        gaps.append("local")

    if action == "merge":
        try:
            tested = integration_id(saved.get("tested"), saved.get("change"))
            expected = integration_id(now.get("integration"), now.get("change"))
        except ValueError:
            gaps.append("integration")
        else:
            if tested != expected:
                stale = True
                gaps.append("integration")
        # Keep false and zero distinct in counts of unresolved issues.
        gaps.extend(k for k, v in MERGE.items() if canonical(saved.get(k)) != canonical(v))

    status = "STALE" if stale else "HOLD" if gaps else "MATCH"
    return dict(status=status, gaps=gaps)


def gates(saved, now=None):
    packet(saved, ["change", "local", "tested", *MERGE])
    if now is None:
        return dict(status="HISTORICAL")
    packet(now, ["change", "integration", *DESTINATIONS, "production"])
    return {action: compare(saved, now, action) for action in DESTINATIONS}


STATES = {"active": "IN_PROGRESS", "succeeded": "CONFIRMED_SUCCESS", "failed": "CONFIRMED_FAILURE"}
NEXT_CHECK = {
    "NOT_STARTED": "check prerequisites and authority",
    "IN_PROGRESS": "observe existing operation read-only",
    "UNKNOWN": "reconcile read-only",
    "CONFIRMED_SUCCESS": "check destination and health read-only",
    "CONFIRMED_FAILURE": "inspect effects read-only",
}


def operation_key(operation):
    record(operation, ["id", "action", "repository", "target", "revision", "artifact"])
    return dict(operation, revision=revision(operation["revision"]))


def destination(operation, nodes):
    """Grade two named nodes. The older version deliberately denies both roles."""
    require(isinstance(nodes, dict) and nodes.keys() <= {"east", "west"}, "unexpected nodes")
    editor_result = {"ledger-26": "denied", "ledger-27": "record-7"}
    observed = matched = passed = 0
    failed = False
    for node in nodes.values():
        record(node, [], ["artifact", "editor", "viewer"])
        artifact, editor, viewer = node.get("artifact"), node.get("editor"), node.get("viewer")
        # A disclosure or probe error matters even while builds differ or identity is missing.
        if viewer in ("record-7", "error") or editor == "error":
            failed = True
        if not isinstance(artifact, str) or artifact not in editor_result:
            continue
        observed += 1
        if editor in ("record-7", "denied") and editor != editor_result[artifact]:
            failed = True
        if artifact == operation["artifact"]:
            matched += 1
            if editor == editor_result[artifact] and viewer == "denied":
                passed += 1
    arrival = ("DIFFERENT", "PARTIAL", "COMPLETE")[matched] if observed == 2 else "NOT_VERIFIED"
    health = "FAIL" if failed else "PASS" if passed == 2 else "NOT_VERIFIED"
    return arrival, health


def observe(saved, now=None):
    """Reconcile one request. Neither visible artifacts nor elapsed time resolve a lost receipt."""
    packet(saved, ["operation", "dispatch"])
    operation = operation_key(saved.get("operation"))
    require(operation["repository"] == "demo/ledger" and operation["target"] == "ledger-test",
            "expected Ledger test destination")
    require(isinstance(operation["id"], str) and re.fullmatch(r"[DR][1-9][0-9]*", operation["id"]),
            "expected request ID")
    require((operation["id"][0], operation["action"], operation["artifact"]) in (
        ("D", "deploy", "ledger-27"), ("R", "rollback", "ledger-26")), "unexpected operation")
    require(saved.get("dispatch") in ("not-sent", "sent", "timeout"), "missing dispatch record")
    if now is None:
        return dict(status="HISTORICAL")
    packet(now, ["operation", "access", "remaining", "history", "nodes"])
    if now.get("access") != "observe-only":
        return dict(status="WITHHELD")
    if operation_key(now.get("operation")) != operation:
        return dict(status="STALE")

    history = now.get("history")
    require(history is None or isinstance(history, str) and history in STATES, "unknown history entry")
    if saved["dispatch"] == "not-sent":
        state = "NOT_STARTED" if history is None else "UNKNOWN"
    else:
        state = STATES.get(history, "UNKNOWN")
    arrival, health = destination(operation, now.get("nodes", {}))
    remaining = now.get("remaining")
    next_check = NEXT_CHECK[state] if type(remaining) is int and remaining > 0 else "stop"
    return dict(status="MATCH", state=state, arrival=arrival, health=health, next_check=next_check)


def main(args):
    if args == ["--help"]:
        print("delivery.py gates EVIDENCE [CURRENT]")
        print("delivery.py observe OPERATION [OBSERVATION]")
        print(BOUNDARY)
        return 0
    try:
        handlers = {"gates": gates, "observe": observe}
        require(len(args) in (2, 3) and args[0] in handlers, "expected saved inputs")
        result = handlers[args[0]](*(read_input(path) for path in args[1:]))
        output = serialize(dict(result, boundary=BOUNDARY))
    except (OSError, ValueError, RecursionError):
        print("Invalid exercise. Supply the named regular JSON files only.", file=sys.stderr)
        return 2
    print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
