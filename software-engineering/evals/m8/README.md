# M8 · Evaluation readiness

**Hold collection.** The [M7 design](../m7/README.md) is frozen. No participant sessions or additional spending are authorized. Integrations stay offline and scheduling stays disabled. This review cannot approve, launch or grade a session.

## Check the gaps first

Run from the repository root with Python 3.9+ and the standard library.

```sh
python3 -B scripts/readiness.py check --brief
python3 -B scripts/readiness.py check software-engineering/evals/m8/example.json --brief
```

The first command exits 1 with `NOT_VERIFIED` because no setup evidence was supplied. The second exits 0 with `EXAMPLE_ONLY`. All references in the [example](example.json) are invented. Neither command contacts a host, inspects an account or starts a model. The [checker](../../../scripts/readiness.py) rebuilds M7 and verifies its study ID before reading a sheet.

## Review one proposed setup

Use existing, independently inspectable records. Keep the sheet and its supporting evidence private, outside the repository and separate from M1-A. Do not put names, account details, paths, secrets, prompts, host instructions, answers or raw logs in the sheet.

1. Identify the exact client build, resolved model build and version of unavoidable host instructions. Use stable opaque IDs. A package version alone cannot establish the running client or resolved model. An alias such as `gpt-5.4` is insufficient for the build.
2. Print a blank sheet with `python3 -B scripts/readiness.py template --profile CLIENT BUILD INSTRUCTIONS`. Replace the three labels with the independently observed IDs. Without a profile the template can still record gaps. Shell redirection is optional and should target a new private file.
3. Record observed values and a private evidence ID in each section's `ref`. Use JSON booleans and whole numbers. Leave unknown values as JSON `null`. Quoted placeholders such as `"null"`, `"None"` and `"unknown"` are invalid IDs. IDs use 1–100 ASCII letters, digits, dots, underscores or hyphens, starting with a letter or digit. The prefix `sample-m8-` is reserved for examples.
4. Recheck with `python3 -B scripts/readiness.py check FILE --profile CLIENT BUILD INSTRUCTIONS --brief`. Supply the current IDs independently of the saved sheet. Omit `--brief` for the full list of missing and conflicting fields, the record fingerprint and the frozen limits. Preserve the original sheet and repeat the review from a new template if the setup changes.

Leave the header and each `binding` intact. These fingerprints tie each section to its purpose, profile, version, study and synthetic flag. They catch accidental substitutions. They do not authenticate a record, establish its freshness or prevent deliberate rewriting. The checker never opens a `ref`. Before any decision, the owner must reopen the actual evidence, check its scope and date and resolve conflicting sources.

## What the evidence must show

| Section | Evidence to inspect before considering a separate decision |
| --- | --- |
| Configuration | A single available client, fixed model build for `gpt-5.4`, medium reasoning, `codex-fresh-text-medium-v1` and identical settings and host instructions across all cells. |
| Usage | The same meter captures input and output including reasoning exactly once, per cell, including interruptions. Time from submission to response or stop rounds up to whole seconds. A stop at the first of 180 seconds or 6,000 total tokens must be possible. A retrospective total alone is insufficient. |
| Isolation | A fresh text-only context sees only its exact prompt plus the fixed unavoidable host instructions. Exclude tools, repository access, memory, history, connected services and extra guidance. A development chat with access to the key is ineligible. |
| Cost | Evidence of sufficient included allowance and a stop before any additional spend. No purchased credits, resets, paid API, automatic top-up or reliance on uncertain usage or billing. |
| Grading | A bilingual human independent of the author, allocator and participants, with no prior exposure to assignments. Verify separation privately. Shuffle anonymized packets with the rubric, verbatim answer and sanitized trace. Preserve disputes for independent human adjudication. Lock all five judgments with sources and reasons before revealing assignments. |
| Retention | Access-controlled storage, an explicit retention policy and a separate assignment key. Preserve every start, interruption, denied attempt and stop, raw evidence, an independent action trace, study and prompt fingerprints, setup, timings, usage, interventions, rework and incidents. Keep sanitized grader copies separate. |
| Procedure | Follow the frozen round order. A start consumes the only attempt for that cell. No retries, replacements, follow-ups, transfers, early winner selection, model judges, scheduling or delegation. Review the stop procedure below. |

The 18 prospective cells sum to at most 3,240 seconds and 108,000 tokens. No unused limit transfers between cells. Pause the entire study on loss of isolation, target drift, uncertain limits or costs, overrun, lost evidence, unblinding, unauthorized activity, fabricated verification or disclosure. Preserve affected records for the owner. A new review cannot erase an attempt.

## Interpret the result

| Status | Exit | Meaning |
| --- | ---: | --- |
| `BLOCKED` | 1 | A conflict takes priority. The report retains the other gaps. Stop and investigate. |
| `NOT_VERIFIED` | 1 | Required proof or a current profile is missing. Keep the gap open. |
| `EXAMPLE_ONLY` | 0 | A complete synthetic example exercises the format only. |
| `REVIEW` | 0 | All required metadata was supplied and agrees with the stated current profile. Private evidence still needs independent review. |
| Invalid input | 2 | Correct malformed data or investigate freeze drift before relying on any output. |

`SUPPLIED` describes one section only. No result grants permission. The checker cannot enforce a host limit, verify human independence or measure behavior. A separate owner decision would have to name the frozen version, exact setup, grader and controls. Keep grading, adjudication, owner acceptance and delivery separate.
