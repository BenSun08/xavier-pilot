"""Assess one optional analysis or replay an analysis/v1 archive. Synthetic inputs only."""
from copy import deepcopy
import os
import re
import sys

import arena
import current
import handoff
import impact
import interrogate
import practice
from evidence import canonical, digest, identifier, record, require, revision, target, text, workspace
from github_events import number
from pilot import serialize

VERSION = "analysis/v1"
RULES = {"impact/v1": impact, "interrogate/v1": interrogate, "arena/v1": arena, "eval/v1": practice}
BOUNDARY = "Synthetic, advisory only. Inspect originals and recheck current authority. No action taken."


def check_target(value):
    """A design binds actual supplied content. Code always includes the observed worktree."""
    if value.get("type") == "design":
        record(value, ["type", "specification", "candidates"])
        require(not current.missing(text(value["specification"], "specification", 10000)), "missing specification")
        candidates = value["candidates"]
        require(isinstance(candidates, list) and candidates, "missing design")
        seen = set()
        for item in candidates:
            record(item, ["id", "content"])
            key = identifier(item["id"])
            require(key not in seen, "duplicate candidate")
            seen.add(key)
            require(not current.missing(text(item["content"], "candidate", 10000)), "missing content")
        return

    record(value, ["type", "repository", "revision", "changes", "snapshot"], ["pr", "base", "run", "attempt"])
    require(value["type"] == "code" and isinstance(value["changes"], list), "invalid code target")
    workspace(value["changes"], value["snapshot"])
    target({k: v for k, v in value.items() if v is not None})
    if value["changes"]:
        require(re.fullmatch("[0-9a-f]{64}", value["snapshot"]) and value["snapshot"].strip("0"),
                "supply the dirty content digest")
    if "pr" in value or "base" in value:
        number(value.get("pr"))
        revision(value.get("base"))
    if "run" in value or "attempt" in value:
        number(value.get("run"))
        number(value.get("attempt"))


def validate_inputs(rule, sources):
    require(isinstance(rule, str) and rule in RULES, "unsupported rule")
    module = RULES[rule]
    record(sources, ["request", "target"], module.ROLES)
    require(all(isinstance(value, dict) for value in sources.values()), "expected JSON objects")
    request = record(sources["request"], ["kind", "question", "synthetic"])
    require(request["kind"] == rule.split("/")[0] and request["synthetic"] is True, "wrong request")
    require(not current.missing(text(request["question"], "question")), "missing request")
    check_target(sources["target"])
    if "parent" in sources:
        require(sources["parent"].get("workflow") == "verify", "expected a verification parent")
        handoff.validate(sources["parent"])
    return module.validate(sources)


def assess(rule, sources):
    facts = validate_inputs(rule, sources)
    assessment, step = RULES[rule].assess(sources, facts)
    result = dict(version=VERSION, kind=sources["request"]["kind"], rule=rule, synthetic=True,
                  input_ids={name: digest(value) for name, value in sources.items()},
                  sources=deepcopy(sources), assessment=deepcopy(assessment), next_action=step, boundary=BOUNDARY)
    return dict(result, analysis_id=digest(result))


def replay(saved, supplied):
    """Check the archive first. A recomputed ID cannot substitute for a derivation."""
    require(saved.get("version") == VERSION, "unsupported archive")
    rebuilt = assess(saved.get("rule"), saved.get("sources"))
    require(canonical(rebuilt) == canonical(saved), "inconsistent archive")
    status = "HISTORICAL"
    if supplied:
        require(supplied.keys() == saved["input_ids"].keys(), "resupply every role")
        validate_inputs(saved["rule"], supplied)
        status = "MATCH" if all(digest(v) == saved["input_ids"][k] for k, v in supplied.items()) else "STALE"
    return dict(status=status, analysis_id=rebuilt["analysis_id"], boundary=BOUNDARY)


def read_roles(args, allowed):
    paths = {}
    for pair in args:
        role, sep, path = pair.partition("=")
        require(sep and path and role in allowed and role not in paths, "invalid input role")
        paths[role] = path
    return {role: current.read_input(path) for role, path in paths.items()}


def main(args):
    if args == ["--help"]:
        print("analysis.py (assess | archive) RULE ROLE=FILE ... | replay ARCHIVE [ROLE=FILE ...]")
        print("Only archive emits the full inputs. Use sanitized synthetic data.")
        print("Rules:", ", ".join(RULES))
        return 0
    try:
        require(os.name == "posix" and len(args) >= 2, "expected POSIX inputs")
        action, subject, *pairs = args
        if action in ("assess", "archive"):
            require(subject in RULES, "unsupported rule")
            allowed = ("request", "target", *RULES[subject].ROLES)
            result = assess(subject, read_roles(pairs, allowed))
            if action == "assess":
                findings = result["assessment"]
                result = dict(rule=subject, status=findings["status"],
                              analysis_id=result["analysis_id"], next_action=result["next_action"],
                              boundary=BOUNDARY)
                if "result" in findings:
                    result["focus"] = findings["result"]
        else:
            require(action == "replay", "unknown action")
            saved = current.read_input(subject)
            require(isinstance(saved.get("rule"), str) and saved["rule"] in RULES, "unknown rule")
            allowed = ("request", "target", *RULES[saved["rule"]].ROLES)
            result = replay(saved, read_roles(pairs, allowed))
        output = serialize(result)
    except (OSError, ValueError, RecursionError):
        print("Invalid or inaccessible analysis. Check the rule, input roles and regular JSON files.",
              file=sys.stderr)
        return 2
    print(output)
    return int(result.get("status") == "STALE")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
