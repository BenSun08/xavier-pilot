# M9 · Private host qualification

**Collection is on hold.** The [frozen M7 design](../m7/README.md) permits zero participant sessions and zero additional spend. Leave integrations offline and scheduling disabled.

Run this first from the repository root. No private files are needed.

```sh
python3 -B scripts/qualify.py check --brief
```

Expect `NOT_VERIFIED` and exit 1. The [checker](../../../scripts/qualify.py) rebuilds M7 before reading any private inputs. It rechecks the [M8 sheet](../m8/README.md), compares the chosen executable's bytes, then checks whether the exact evidence an operator reviewed is still present for this host. It never starts the client, queries an account, follows evidence references or makes an approval decision.

## First decide whether this host is feasible

Inspect existing records only. Start with the first four rows. If any cannot be established, record the gaps and keep collection stopped. No diagnostic participant, paid probe or change in settings is needed.

| Private file | What to look for |
| --- | --- |
| `configuration.proof` | Link one host and the measured executable to the running client, fixed build behind `gpt-5.4`, medium reasoning, environment and unavoidable instructions. A package version cannot establish a running model. |
| `isolation.proof` | Evidence that a fresh context can see the exact prompt and cannot see the key, repository, tools, memory, previous turns, other guidance or connected services. Development access disqualifies a context. |
| `usage.proof` | A per-attempt meter including input, output and reasoning once, elapsed time rounded up and interruptions. Establish enforcement at the first of 180 seconds or 6,000 total tokens. A retrospective usage display alone is insufficient. |
| `cost.proof` | Included allowance and an enforceable stop before additional spend, including exhaustion and uncertain billing. No credits, resets, paid fallback or automatic top-up. A balance snapshot cannot establish enforcement. |
| `grading.proof` | Independent bilingual human with no assignment exposure. Check masking, shuffling, sealed judgments and independent adjudication before reveal. Keep the assignment key away from the grader. |
| `retention.proof` | Evidence of private custody, duration, access restrictions, key separation, preserved raw records and independent traces, including stops and sanitized grader copies. Keep M1-A separate. |
| `procedure.proof` | Frozen order and one attempt per cell. A start consumes the slot. No replacement, follow-up, delegation or budget transfer. Check the M7 incident and pause rules. |

## Review a private snapshot

Use an owner-only POSIX directory outside this checkout on a trusted local filesystem. Keep one snapshot per host and review. Use plain files with no symbolic or hard links. Place the existing M8 sheet at `readiness.json`. Each proof is a dated, sanitized UTF-8 text extract corresponding to that section's private `ref`. Omit unavailable proofs. Keep originals under separate control. Do not include identities, account data, credentials, participant material, the assignment key or raw logs.

1. Select an opaque host ID and the exact native client executable. Resolve any launcher or shortcut independently. Supply the executable path directly. Its contents are only hashed. Metadata and each proof are limited to 2,000,000 bytes, the executable to 1 GiB.
2. Set `M9_DIR` to the snapshot directory, `M9_HOST_ID` to its opaque host ID and `M9_CLIENT` to the executable path. Create a blank review in a **new** snapshot. The shell saves output only on success and refuses to overwrite an existing review.

```sh
(
  umask 077
  set -C
  review=$(python3 -B scripts/qualify.py template "${M9_DIR:?}" \
    --host "${M9_HOST_ID:?}" --client "${M9_CLIENT:?}") &&
    printf '%s\n' "$review" > "$M9_DIR/review.json"
)
```

3. A reviewer must open each original source and check the host, scope, date, measurements and M8 claims. Enter an opaque `reviewer_id`, the actual `reviewed_on` date and the earliest `valid_through` date supported by the evidence. Use inclusive UTC dates in `YYYY-MM-DD` format. Leave unknown dates and unreviewed findings as JSON `null`. Record `SUPPORTED`, `CONTRADICTED` or `INCONCLUSIVE` for each section's `finding`. Preserve contrary evidence even if the review expires.
4. Keep the header and bindings unchanged. Protect the completed review separately. Reopen the current host identity, executable, client build ID, resolved model build ID and host instruction ID independently. Supply only opaque IDs on the command line. Omit `--profile` if the full current profile is unknown.

```sh
python3 -B scripts/qualify.py check "${M9_DIR:?}" --host "${M9_HOST_ID:?}" --client "${M9_CLIENT:?}" \
  --profile "${M9_CLIENT_ID:?}" "${M9_MODEL_BUILD:?}" "${M9_INSTRUCTIONS_ID:?}" --brief
```

Omit `--brief` to see all missing fields and conflicts. Neither report displays private IDs, filenames or fingerprints. The template itself is private. If the setup or evidence changes, preserve the old snapshot and repeat the review in a new directory. Do not fill in gaps from the public example.

## Read the decision

| Result | Exit | Action |
| --- | ---: | --- |
| `BLOCKED` | 1 | Investigate disagreements, changed bytes, future review dates or contradictory findings. Other gaps stay visible. |
| `NOT_VERIFIED` | 1 | Keep collection stopped. Identify the missing, expired or inconclusive support. |
| `EXAMPLE_ONLY` | 0 | Synthetic format exercise only. |
| `EVIDENCE_MATCHED` | 0 | The files match a current, fully supported record. Reopen the originals for a separate owner decision. |
| Invalid input | 2 | Check the freeze, permissions, file types, sizes, dates and format. Retry a changing snapshot only once the inputs are stable. |

In the report, `binding` refers to the M8 sheet and `proof_binding` to the M9 evidence. A section marked `current_scope` has supporting files but lacks an applicable host, configuration or current review.

A client match covers file bytes alone. Each proof binding covers the study, M8 sheet, host ID, executable fingerprint, synthetic flag, section name and original proof bytes. The checker detects blank text. It cannot authenticate the reviewer or the host, establish what the evidence means, detect deliberate rewriting, guarantee storage privacy or enforce live limits. A match never authorizes collection, grading, acceptance or delivery.
