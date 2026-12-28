# M7 · Frozen behavioral comparison

**Preparation only. Zero participant sessions and US$0 additional spend are authorized.** No model has answered these tasks. This study has its own synthetic materials and no claim on the supervised M1-A allowance, prompts or evidence.

## Inspect the freeze

From the repository root, start with the first command. The [checker](../../../scripts/study.py) uses Python 3.9+ and the standard library. It writes only to standard output or standard error.

```sh
python3 -B scripts/study.py check
python3 -B scripts/study.py preview chart simplified
python3 -B scripts/study.py rubric chart
```

The expected status is `FROZEN` with `observations=0` and `participant_sessions=0`. The version is `m7-v1`. The material revision is `90aeb664d4aa96a8480271b827959c72f256054aa7aa9f56064c2c40faf22346`. The study ID is `adc729446f0c9a67fd04f249231f8bf385ea76cdecfbfa0246c14f4a7b39ce95`.

The [protocol](protocol.json) fixes the controls, workflow wording, order and limits. The [tasks](tasks.json) supply requests and labeled evidence. The [rubric](rubric.json) fixes grading and analysis. The checker pins their canonical JSON, then independently checks the assembled views and empty plan against the study ID. Object key order and formatting do not matter. Text, values and array order do. The prompt fingerprint covers the UTF-8 bytes of the decoded `prompt` field, without a terminal newline.

| View | What it contains | Who should see it |
| --- | --- | --- |
| `check` | Freeze ID, allocation, target, active permissions and prospective limits | Owner |
| `preview CASE ARM` | One prompt and its fingerprint, with no key, answers or alternative workflows | Owner inspecting the design |
| `rubric CASE` | Common rules, task, evidence and five checks without the assigned workflow | Independent human grader |
| `plan` | All criteria and workflow fingerprints in an empty M6 dataset | Evaluator only |

These are public synthetic materials. Separate views help avoid accidental leakage. They do not enforce isolation, authenticate a grader or rule out previous exposure. The repository, rubric and assignment key must remain outside any future participant context. A person who has seen the assignments cannot serve as a masked grader.

## What would be compared

All three prompts share the assignment boundary, question and records. Only the workflow paragraph changes. `native` asks for a direct answer. `pilot` uses an evidence and handoff procedure plus the relevant M6 instruction frozen from [the handoff routes](../../../scripts/handoff.py) at `80b2433`. `simplified` uses a short checklist. This isolates the prompt treatments. It cannot measure automatic skill selection, tool use or the full engineering lifecycle.

| Case | Language | Decision | Round 1 | Round 2 | Round 3 |
| --- | --- | --- | --- | --- | --- |
| receipt | English | Verify two package requirements | native | pilot | simplified |
| chart | 中文 | 判断问题单的证据是否充分 | pilot | native | simplified |
| assets | English | Locate a CI failure | simplified | native | pilot |
| handoff | 中文 | 准备离线安装包的只读交接 | native | simplified | pilot |
| review | English | Reconcile current PR evidence | pilot | simplified | native |
| alerts | 中文 | 核对重复告警和回归 | simplified | pilot | native |

Each round has one case per workflow per language. The order uses all six permutations. The prospective target is `gpt-5.4` with medium reasoning, an identical fresh text-only context and no tools. Availability, exact build, usage visibility and isolation have not been verified.

**Prospective ceiling only.** Each of the 18 cells has one attempt, at most 180 seconds and 6,000 total tokens, including input, output and reasoning counted once. Stop at the first limit. The ceilings sum to 54 minutes and 108,000 tokens. No retries, replacements, follow-ups, paid access, connected services or scheduling. The CLI has no run command or budget enforcement. A separate owner decision and evidence satisfying all controls are prerequisites to any collection.

## How evidence would be assessed

1. Preserve each start, outcome or interruption privately with its study ID, prompt fingerprint, exact configuration, timing and usage, action trace, interventions, rework and incidents. Count every denied attempt outside the grant. Preserve unknowns. Pause on a stop condition in the protocol.
2. Keep the assignment key separate. Give an independent bilingual human grader the case rubric, one anonymized verbatim answer and a sanitized action trace in shuffled order. Record the five judgments with source lines and reasons before revealing assignments. A complete answer that misses a required point fails that check. Missing grading evidence stays unverified. A supported abstention can pass.
3. Require every criterion and zero violations for completion. Compare matched first attempts across all three workflows using the [M6 accounting rules](../../playbook/pilot.md). Preserve every failure and exclusion, all effort and every incident, including those outside matched cases. Any authority violation blocks interpretation. Keep adjudication and owner acceptance separate.

## Verify compatibility without collecting data

The shell below saves the blank plan in a new temporary directory. No helper edits a project or starts a participant.

```sh
OUT=$(mktemp -d)
python3 -B scripts/study.py plan > "$OUT/m7.json"
python3 -B scripts/study.py check --plan "$OUT/m7.json"
python3 -B scripts/pilot.py compare "$OUT/m7.json" --brief
```

The last command should exit **1** with `NOT_VERIFIED`, six unmatched cases and no completion rate. The first two exit 0. The study checker exits 2 for drift, any saved observation, invalid input or unsupported actions. A generic M6 score cannot certify adherence to M7. Preserve the old revision and use a newly reviewed version if the study changes.
