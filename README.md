# Xavier Pilot

Recover a familiar project, check an agreed outcome, compare verification reports or investigate a saved Issue, CI failure or pull request. The local CLI reads JSON and prints a brief or a reusable result. It needs Python 3.9+ and the standard library. Git is used only by the disposable recovery tests.

## Review the proposed 0.1.0 suite

The owner retained 16 roles and authorized design revision and planning. **Implementation awaits confirmation.** The commands below describe the existing offline tools. Read the [architecture](docs/architecture.md), [milestone roadmap](docs/roadmap.md), [work packages and acceptance criteria](docs/implementation-plan.md), [synthetic scenarios](docs/scenarios.md) or [中文评阅稿](docs/xavier-pilot-review.html).

## Try the offline examples

Run from the repository root. The inputs and diagnoses are synthetic. No installation, account, model, credentials or network is required.

```sh
D=software-engineering/examples
python3 -B scripts/pilot.py event issues "$D/issue.json" --target "$D/target.json" --brief
python3 -B scripts/pilot.py event workflow_run "$D/run.json" --jobs "$D/jobs.json" --target "$D/target.json" --brief
python3 -B scripts/pilot.py event pull_request "$D/pr.json" --target "$D/pr-target.json" --follow-up "$D/pr-follow-up.json" --brief
python3 -B scripts/pilot.py maintenance "$D/plan.json" "$D/failed.json" "$D/plan.json" "$D/maintenance.json" --brief
python3 -B scripts/pilot.py compare "$D/trials.json" --brief
```

- **Issue 9** reports a crash during import. The expected outcome is to stay open. The brief points to code and a test, flags a missing reproduction and gives the approval claim in a comment no authority.
- **Run 71, attempt 2** failed on Windows in job 14, step 4. Log line 3 reports a missing module. Compare the packaged file list with the runtime search path. The passing macOS job covers a different check. A complete analysis still reports a failed build.
- **PR 7** has an open finding on an outdated line. Review 31 covers an older head and packaged startup is pending. Inspect thread T1 against the current diff. The CLI neither posts comments nor changes the PR.
- **Maintenance** finds an order regression and another reported Windows startup failure. Replay the same failed report twice to see the current failure without a new alert. Comparisons are manual and scheduling stays disabled.
- **Workflow evaluation** compares saved first attempts from native Codex, Xavier Pilot and a simplified checklist. Each completes one of two matched cases in the [invented dataset](software-engineering/examples/trials.json). Look for the different cases behind that tie, a missing comparison and a retry. No model runs.

Omit `--brief` to get a versioned JSON result. The [playbook](software-engineering/playbook/pilot.md) shows how to save it privately, validate it, reopen it with a fresh target and ask a short question in English or Chinese. The [roadmap](docs/roadmap.md) separates implemented behavior from pending decisions.

## Inspect the frozen study

Run `python3 -B scripts/study.py check` to verify the [M7 tasks, workflow prompts, human grading key and budgets](software-engineering/evals/m7/README.md). The six fresh cases have **zero observations**. The 18 prospective attempts describe the design. No participant sessions are authorized. The M6 example above remains a separate scoring demonstration.

## Assess evaluation readiness

Run `python3 -B scripts/readiness.py check --brief` to see the seven evidence gaps. With no setup evidence it returns `NOT_VERIFIED` and exits 1. The [M8 guide](software-engineering/evals/m8/README.md) shows how to review one proposed setup privately. The example in the checks below returns `EXAMPLE_ONLY`. Even complete metadata requires independent review and separate owner authorization before collection.

## Check a private host

Run `python3 -B scripts/qualify.py check --brief` for the [M9 host qualification](software-engineering/evals/m9/README.md) checklist. With no records it exits 1. On a POSIX host you can compare a private M8 sheet, a selected executable and seven supporting files with a dated review. The checker never starts the executable. A match covers the reviewed files only. **Collection remains on hold.**

## Other starting points

| Goal | Start here |
| --- | --- |
| Resume a familiar project without edits | [Planning-only recovery](software-engineering/playbook/resume.md) |
| Verify one acceptance criterion | [Portable skill](software-engineering/skills/xavier-feature-verification/SKILL.md) and [example plan](software-engineering/examples/plan.json) |
| Audit matched cases, failures and effort | [Workflow evaluation guide](software-engineering/playbook/pilot.md) and [synthetic observations](software-engineering/examples/trial-observations.md) |
| Inspect the supervised M1-A procedure | [Owner guide](software-engineering/evals/manual.md) and [amendment](docs/m1-a.md) |

## Check the project

```sh
python3 -B scripts/check_m1a.py
python3 -B scripts/test_m1a.py
python3 -B scripts/test_manual_m1a.py
python3 -B -m unittest discover -s scripts
python3 -B software-engineering/evals/case.py test
python3 -B software-engineering/examples/demo/test_importer.py
python3 -B scripts/measure_maintenance.py
python3 -B scripts/study.py check
python3 -B scripts/readiness.py check software-engineering/evals/m8/example.json --brief
```

The tests use disposable synthetic repositories and local snapshots. The [maintenance measurement](scripts/measure_maintenance.py) scores false alerts and misses on 26 labeled pairs. These commands do not start chats, install skills, contact GitHub or verify an actual Windows package. A process exit never authorizes a change.
