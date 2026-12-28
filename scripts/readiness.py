"""Review evidence about a proposed setup for M7. Never start or authorize a session."""
import argparse
from pathlib import Path
import re

from evidence import digest, identifier, record, require
from pilot import read, serialize
import study


VERSION = "m8-v1"
M7 = "adc729446f0c9a67fd04f249231f8bf385ea76cdecfbfa0246c14f4a7b39ce95"
PROFILE = ("client_build", "model_build", "host_instructions")
PLACEHOLDERS = {
    "unknown", "latest", "default", "current", "unverified", "tbd", "null", "none",
    "not_verified", "not-verified", "notverified", "unset", "unspecified", "unavailable", "missing",
}
GUIDANCE = {
    "configuration": "Confirm one exact client, resolved model build, settings and host instructions.",
    "usage": "Verify per-attempt totals, timing and a stop at the first frozen limit.",
    "isolation": "Check fresh text-only contexts without tools, history, repository or extra guidance.",
    "cost": "Confirm included-only capacity and a hard stop before any additional spend.",
    "grading": "Confirm an independent bilingual human, masked packets and locked grades.",
    "retention": "Verify private storage, independent traces and preservation of every stop.",
    "procedure": "Check the fixed order, one attempt per cell and incident stop procedure.",
}


def frozen():
    # A future study version needs its own readiness review, even if valid on its own.
    material = study.build()
    require(study.STUDY_ID == M7 and digest(material) == M7, "expected the reviewed M7 freeze")
    return material


def requirements(material):
    """Values come from the frozen design. The str marker calls for an opaque evidence ID."""
    target = material["check"]["target"]
    limits = material["check"]["prospective"]
    return {
        "configuration": dict(model=target["model"], reasoning=target["reasoning"],
                              environment=target["environment"], target_available=True,
                              fixed_build_and_settings=True),
        "usage": dict(meter_id=str, per_cell_totals=True, input_and_output=True, reasoning_counted_once=True,
                      elapsed_rounded_up=True, interruptions_visible=True,
                      seconds_per_attempt=limits["seconds_per_attempt"],
                      tokens_per_attempt=limits["tokens_per_attempt"], stop_at_first_limit=True,
                      unused_capacity_transfers=False),
        "isolation": dict(fresh_text_only=True, exact_prompt_only=True, tools=bool(target["tools"]),
                          repository=False, memory_or_history=False, connected_services=False,
                          other_guidance=False),
        "cost": dict(included_only=True, allowance_confirmed=True, additional_usd=limits["additional_usd"],
                     credits_or_resets=False, paid_api=False, automatic_top_up=False, stop_on_uncertainty=True),
        "grading": dict(grader_id=str, author_id=str, allocator_id=str, bilingual_human=True,
                        model_judges=False, independent_of_participants=True, assignments_seen=False,
                        shuffled_masked_packets=True, independent_adjudication=True, lock_before_reveal=True),
        "retention": dict(store_id=str, retention_policy_id=str, private_off_repo=True,
                          separate_assignment_key=True, independent_trace=True, all_starts_and_stops=True,
                          preserve_raw_evidence=True, sanitized_grader_copy=True, separate_from_m1a=True),
        "procedure": dict(frozen_order=True, attempts_per_cell=limits["attempts_per_cell"],
                          start_consumes_slot=True, retries=limits["retries"], follow_ups=limits["follow_ups"],
                          scheduling=False, delegation=False, stop_on_incident=True),
    }


def label(value):
    result = identifier(value)
    require(result.lower() not in PLACEHOLDERS, "use a specific ID or JSON null")
    return result


def profile(values, target):
    if values is None:
        return dict.fromkeys(PROFILE)
    require(len(values) == len(PROFILE), "expected three profile IDs")
    result = {k: label(v) if v is not None else None for k, v in zip(PROFILE, values)}
    require((result["model_build"] or "").lower() != target["model"].lower(),
            "the target alias alone does not identify a model build")
    return result


def binding(header, section):
    return digest(dict(header, section=section))


def example_id(value):
    return isinstance(value, str) and value.casefold().startswith("sample-m8-")


def template(material, setup=None, *, synthetic=False):
    header = dict(version=VERSION, study_id=M7, synthetic=synthetic,
                  profile=profile(setup, material["check"]["target"]))
    checks = {name: dict.fromkeys(["ref", *fields]) for name, fields in requirements(material).items()}
    for name, row in checks.items():
        row["binding"] = binding(header, name)
    return dict(header, checks=checks)


def check_section(name, row, expected, header):
    fields = dict(ref=str, binding=binding(header, name), **expected)
    require(isinstance(row, dict) and row.keys() <= fields.keys(), "invalid fields in " + name)
    missing, conflicts = [], []
    for field, wanted in fields.items():
        value = row.get(field)
        if value is None:
            missing.append(field)
        elif wanted is str:
            label(value)
            if not header["synthetic"] and example_id(value):
                conflicts.append(field)
        else:
            require(type(value) is type(wanted), "invalid type for " + field)
            if type(value) is int:
                require(value >= 0, "negative " + field)
            if value != wanted:
                conflicts.append(field)
    return missing, conflicts


def assess(material, data, current=None):
    expected = requirements(material)
    record(data, ["version", "study_id", "synthetic", "profile", "checks"])
    require(data["version"] == VERSION and type(data["synthetic"]) is bool, "invalid readiness header")
    require(isinstance(data["study_id"], str) and re.fullmatch(r"[a-f0-9]{64}", data["study_id"]),
            "invalid study_id")
    require(isinstance(data["checks"], dict) and data["checks"].keys() <= expected.keys(), "invalid checks")
    saved = record(data["profile"], PROFILE)
    target = material["check"]["target"]
    setup = profile([saved[k] for k in PROFILE], target)
    observed = profile(current, target)
    header = {k: data[k] for k in ("version", "study_id", "synthetic", "profile")}

    results = {}
    for name, fields in expected.items():
        row = data["checks"].get(name, {})
        missing, conflicts = check_section(name, row, fields, header)
        if name == "configuration":
            if data["study_id"] != M7:
                conflicts.append("study_id")
            missing.extend(k for k in PROFILE if setup[k] is None)
            if not data["synthetic"]:
                conflicts.extend(k for k in PROFILE if example_id(setup[k]))
                if None in observed.values():
                    missing.append("current_profile")
            if any(setup[k] != observed[k] for k in PROFILE if setup[k] and observed[k]):
                conflicts.append("current_profile")
        if name == "grading" and row.get("grader_id"):
            for role in ("author_id", "allocator_id"):
                if row["grader_id"].casefold() == (row.get(role) or "").casefold():
                    conflicts.append(role)
        state = "BLOCKED" if conflicts else "NOT_VERIFIED" if missing else "SUPPLIED"
        reported = any(v is not None for k, v in row.items() if k != "binding")
        results[name] = dict(status=state, missing=missing, conflicts=conflicts, reported=reported)

    states = {entry["status"] for entry in results.values()}
    if "BLOCKED" in states:
        status = "BLOCKED"
    elif "NOT_VERIFIED" in states:
        status = "NOT_VERIFIED"
    else:
        status = "EXAMPLE_ONLY" if data["synthetic"] else "REVIEW"
    return dict(version=VERSION, study_id=M7, synthetic=data["synthetic"], status=status,
                record_id=digest(data), checks=results, observations=material["check"]["observations"],
                prospective=material["check"]["prospective"], authorization=material["check"]["authorization"],
                collection_allowed=False)


def brief(report):
    marker = "Synthetic " if report["synthetic"] else ""
    budget = report["prospective"]
    lines = [f'{marker}M8 {report["status"]} | M7 {report["study_id"][:12]}',
             "No participant runs. No spending, integrations or scheduling. No approval transfers.",
             f'Prospective only | {budget["attempts"]} attempts | {budget["seconds_per_attempt"]} s '
             f'and {budget["tokens_per_attempt"]} tokens each']
    priority = ("BLOCKED", "NOT_VERIFIED", "SUPPLIED")
    for name, row in sorted(report["checks"].items(), key=lambda item: priority.index(item[1]["status"])):
        line = f'{name} | {row["status"]}'
        if row["status"] != "SUPPLIED":
            line += " | " + GUIDANCE[name]
        lines.append(line)
        if row["conflicts"]:
            lines.append("  conflicts | " + ", ".join(row["conflicts"]))
        if row["missing"] and row["reported"]:
            lines.append("  missing | " + ", ".join(row["missing"]))
    lines.append("Reopen the private evidence before any separate owner decision.")
    return "\n".join(lines)


class PrivateParser(argparse.ArgumentParser):
    def error(self, message):
        # argparse can quote a private file name or ID even before opening a sheet.
        super().error("invalid arguments. Use --help to check the command and options.")


def main():
    cli = PrivateParser(description=__doc__, allow_abbrev=False)
    sub = cli.add_subparsers(dest="action", required=True)
    blank = sub.add_parser("template", help="print an empty metadata sheet", allow_abbrev=False)
    check = sub.add_parser("check", help="inspect a saved sheet or list all gaps", allow_abbrev=False)
    for parser in (blank, check):
        parser.add_argument("--profile", nargs=3, action="append", metavar=("CLIENT", "BUILD", "INSTRUCTIONS"),
                            help="independently observed opaque IDs for this setup")
    check.add_argument("sheet", type=Path, nargs="?")
    check.add_argument("--brief", action="store_true")
    args = cli.parse_args()
    try:
        material = frozen()
        require(not args.profile or len(args.profile) == 1, "supply one profile")
        current = args.profile[0] if args.profile else None
        if args.action == "template":
            print(serialize(template(material, current)))
            return 0
        data = read(args.sheet) if args.sheet else template(material, current)
        report = assess(material, data, current)
        print(brief(report) if args.brief else serialize(report))
        return int(report["status"] in ("NOT_VERIFIED", "BLOCKED"))
    except OSError:
        cli.exit(2, "Cannot read study materials or evidence sheet. Check local file access.\n")
    except (ValueError, RecursionError) as error:
        cli.exit(2, f"Invalid evidence: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
