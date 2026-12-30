"""Rehearse saved Ledger delivery decisions. Never contact a provider or perform an action."""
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
    require(change["repository"] == "demo/ledger" and change["snapshot"] is None, "expected clean Ledger")
    base, head = revision(change["base"]), revision(change["head"])
    require(base != head, "expected a change")
    return base, head


def check_integration(tested, change):
    record(tested, ["pr", "run", "attempt", "revision"])
    for field in ("pr", "run", "attempt"):
        number(tested[field])
    require(revision(tested["revision"]) not in change_id(change), "expected the integration revision")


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
    change = saved.get("change")
    if change is not None and now.get("change") is not None and change != now["change"]:
        stale = True
        gaps.append("change")
    else:
        try:
            change_id(change)
            change_id(now.get("change"))
        except ValueError:
            gaps.append("change")
    if saved.get("local") != LOCAL:
        gaps.append("local")

    if action == "merge":
        tested, expected = saved.get("tested"), now.get("integration")
        try:
            check_integration(tested, change)
            check_integration(expected, now.get("change"))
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


def main(args):
    if args == ["--help"]:
        print("delivery.py gates EVIDENCE [CURRENT]")
        print(BOUNDARY)
        return 0
    try:
        require(len(args) in (2, 3) and args[0] == "gates", "expected saved inputs")
        result = gates(*(read_input(path) for path in args[1:]))
        output = serialize(dict(result, boundary=BOUNDARY))
    except (OSError, ValueError, RecursionError):
        print("Invalid exercise. Supply the named regular JSON files only.", file=sys.stderr)
        return 2
    print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
