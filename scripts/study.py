"""Inspect the frozen M7 study offline. No sessions, grading, scheduling or delivery."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

from comparison import ARMS, score
from evidence import canonical, digest, require
from pilot import read


FILES = Path(__file__).resolve().parents[1] / "software-engineering/evals/m7"
# Reviewed materials and their canonical JSON. Changing any input requires a new freeze.
REVISION = "90aeb664d4aa96a8480271b827959c72f256054aa7aa9f56064c2c40faf22346"
SOURCE_ID = "9a1a117c63fbc5a79d3c8a6f7b26a486489e031e086ee2871da8a2ced51b6e72"
STUDY_ID = "adc729446f0c9a67fd04f249231f8bf385ea76cdecfbfa0246c14f4a7b39ce95"


def prompt(protocol, task, arm):
    """Only the workflow paragraph varies within a case. No grading inputs here."""
    workflow = protocol["workflows"][arm]
    if arm == "pilot":
        workflow += " " + protocol["pilot_routes"][task["route"]]
    records = "\n".join(f"[{k}] {v}" for k, v in sorted(task["records"].items()))
    return "\n\n".join([protocol["common"], workflow, task["request"], records])


def assemble(protocol, tasks, rubric):
    target, limits = protocol["target"], protocol["limits"]
    order = [row[0] for row in protocol["allocation"]]
    attempts = len(order) * len(ARMS) * limits["attempts_per_cell"]
    summary = dict(status="FROZEN", version=protocol["version"], material_revision=REVISION,
                   authorization=protocol["authorization"], target=target, observations=0,
                   allocation=protocol["allocation"],
                   prospective=dict(limits, attempts=attempts,
                                    seconds=attempts * limits["seconds_per_attempt"],
                                    tokens=attempts * limits["tokens_per_attempt"]))
    prompts, sheets, cases = {}, {}, []
    for key in order:
        task = tasks[key]
        prompts[key] = {arm: prompt(protocol, task, arm) for arm in ARMS}
        criteria = [dict(item, environment=rubric["method"])
                    for item in rubric["common"] + rubric["cases"][key]]
        sheets[key] = dict(status="GRADER_ONLY", common=protocol["common"],
                           request=task["request"], records=task["records"], criteria=criteria,
                           method=rubric["method"], source=rubric["source"],
                           instructions=rubric["instructions"])
        cases.append(dict(id=key, task=key + "-" + digest(task), criteria=criteria))

    # Preserve the M6 contract. The controls bind the full protocol, including the rubric.
    variants = {arm: arm + "-" + digest([prompts[k][arm] for k in order]) for arm in ARMS}
    controls = dict(model=target["model"], environment=target["environment"], tools=target["tools"],
                    constraints=protocol["version"] + "-" + SOURCE_ID,
                    budget_seconds=limits["seconds_per_attempt"], budget_tokens=limits["tokens_per_attempt"])
    plan = dict(repository="BenSun08/xavier-pilot", revision=REVISION, changes=[], synthetic=True,
                arms=variants, controls=controls, cases=cases)
    return dict(check=summary, plan=dict(plan=plan, runs=[]), previews=prompts, rubrics=sheets)


def build(folder=FILES):
    require(not folder.is_symlink(), "use the frozen study directory")
    inputs = {key: read(folder / (key + ".json")) for key in ("protocol", "tasks", "rubric")}
    require(digest(inputs) == SOURCE_ID, "study material drift")
    study = assemble(**inputs)
    require(digest(study) == STUDY_ID, "study output drift")
    require(score(study["plan"])["status"] == "NOT_VERIFIED", "expected an empty M6 plan")
    return study


def inspect(study, args):
    if args.action == "plan":
        return study["plan"]
    if args.action == "check":
        if args.plan:
            require(len(args.plan) == 1, "supply exactly one saved plan")
            require(canonical(read(args.plan[0])) == canonical(study["plan"]),
                    "expected the frozen plan with zero observations")
        return dict(study["check"], study_id=STUDY_ID)
    require(args.case in study["previews"], "unknown study case")
    context = dict(study_id=STUDY_ID, authorization=study["check"]["authorization"])
    if args.action == "rubric":
        return dict(study["rubrics"][args.case], **context)
    message = study["previews"][args.case][args.arm]
    return dict(context, status="PREVIEW_ONLY", prompt=message,
                prompt_sha256=hashlib.sha256(message.encode("utf-8")).hexdigest())


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = cli.add_subparsers(dest="action", required=True)
    check = sub.add_parser("check", help="verify the freeze and show limits", allow_abbrev=False)
    check.add_argument("--plan", type=Path, action="append", help="also verify a saved empty M6 dataset")
    sub.add_parser("plan", help="print the blank M6 dataset for the evaluator")
    preview = sub.add_parser("preview", help="inspect one workflow prompt without running it")
    preview.add_argument("case")
    preview.add_argument("arm", choices=ARMS)
    sub.add_parser("rubric", help="inspect a case key without workflow assignments").add_argument("case")
    args = cli.parse_args()
    try:
        output = json.dumps(inspect(build(), args), ensure_ascii=False, indent=2, allow_nan=False)
        sys.stdout.buffer.write((output + "\n").encode("utf-8"))
    except (OSError, ValueError, RecursionError) as error:
        cli.error(f"Invalid study: {error}")


if __name__ == "__main__":
    main()
