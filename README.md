# Xavier Pilot

Investigate a saved Issue, failed build or pull request, check a reported result against a plan, and hand the evidence to a fresh session. The Python CLI reads local JSON and returns a brief or a versioned record. No installation, credentials, model or network access is needed.

## Try a saved CI failure

From the repository root with Python 3.9+ and the standard library, run this synthetic example.

```sh
D=software-engineering/examples
python3 -B scripts/pilot.py event workflow_run "$D/run.json" --jobs "$D/jobs.json" --target "$D/target.json" --brief
```

Look for **analysis PASS · build FAIL**. Run 71, attempt 2 failed on Windows in job 14, step 4. The log names a missing module. The [diagnosis exercise](software-engineering/playbook/diagnose.md) shows how package contents and the runtime search path would distinguish two causes. The macOS job tested something else.

Omit `--brief` for JSON. The [playbook](software-engineering/playbook/pilot.md#save-and-resume) shows how to save it privately, validate it and resume against a fresh target. A result never grants permission to act.

## Choose a task

| Goal | Start here |
| --- | --- |
| Inspect all 16 roles, exercises and evidence | [Offline guide · 离线候选版指南](software-engineering/playbook/offline.md) · [Practice cases](software-engineering/evals/m15/cases.md) |
| Decide when to use Xavier and where to stop | [Essential practice requests · 中英对照](software-engineering/playbook/essential.md) |
| Check prerequisites and protect unfinished work | [Project entry · 从哪里开始](software-engineering/playbook/start.md) |
| Predict a CSV result and trace the code | [Exercise only · 先做预测](software-engineering/examples/orchard/exercise.md) · [Reading guide](software-engineering/playbook/learn.md) |
| Follow a CSV change from intent to combined review | [Six-role walkthrough](software-engineering/workflows/essential.md) · [Worked handoff](software-engineering/examples/essential/handoff.md) |
| Recover a familiar project without edits | [Planning-only recovery](software-engineering/playbook/resume.md) |
| Recheck a saved decision against current inputs | [Fresh-session exercise](software-engineering/playbook/pilot.md#recover-a-decision-in-a-fresh-session) |
| Check a reported pass or failure | [Standalone verifier](software-engineering/skills/xavier-feature-verification/SKILL.md) and [CLI example](software-engineering/playbook/pilot.md#verify-one-criterion-without-losing-the-rest) |
| Trace a packaging risk with optional evidence replay | [Impact · 追踪隐含依赖](software-engineering/playbook/impact.md) |
| Check whether a finding was independently reproduced | [Interrogate · 复核已有发现](software-engineering/playbook/interrogate.md) |
| Compare supplied designs or code under common limits | [Arena · 比较已有方案](software-engineering/playbook/arena.md) |
| Check one practice against a matched control | [Eval · 评估一项做法](software-engineering/playbook/eval.md) |
| Check whether a push or merge would deploy to production | [Delivery · 核对交付条件](software-engineering/playbook/delivery.md) |
| Separate a project fix from an improvement idea | [Retrospective · 复盘交付](software-engineering/playbook/retrospective.md) |
| Inspect a saved report or review | [Issue and CI](software-engineering/playbook/pilot.md#investigate-a-saved-issue-or-failed-workflow) · [PR follow-up](software-engineering/playbook/pilot.md#follow-up-on-a-saved-pull-request) |
| Investigate a regression or compare workflows | [Maintenance](software-engineering/playbook/pilot.md#compare-verification-snapshots) · [Matched synthetic attempts](software-engineering/playbook/pilot.md#compare-saved-workflow-attempts) |
| Inspect evaluation limits | [M1-A owner amendment](docs/m1-a.md) · [M7 freeze, M8 readiness and M9 host evidence](software-engineering/README.md) |

## Review 0.1.0 offline

The [roadmap](docs/roadmap.md) separates the 16 offline roles from pending host validation. Start with the [CSV walkthrough](docs/architecture.md#3-from-design-review-to-a-csv-example) or [中文评阅稿](docs/xavier-pilot-review.html). For a specific change, use the [implementation plan](docs/implementation-plan.md), [scenarios](docs/scenarios.md) and [glossary](GLOSSARY.md). Implementation requires explicit approval.

## Check the project

With Git, Python 3.9+ and a POSIX environment, run the same checks as [CI](.github/workflows/checks.yml).

```sh
python3 -B scripts/check.py
```

See [Contributing](CONTRIBUTING.md) for focused tests, expected failures, review and delivery. [AGENTS.md](AGENTS.md) maps the repository for coding agents. The checks exercise local examples and disposable fixtures. They cannot establish model behavior, a working Windows package or owner acceptance.
