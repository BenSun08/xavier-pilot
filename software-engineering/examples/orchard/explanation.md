# Orchard worked explanation · 144c66f

For comparison after the learner's attempt. These are synthetic operator observations, with no learner assessment. The source versions and the later parser change are recorded in the [reading guide](../../playbook/learn.md#source-versions).

## Follow an input

**L1 · Outcome.** With `id,id` then `7,2` the original preview prints `["2"]`, exits 0 and writes no error. The header alone prints `[]`, also with exit 0. Both contradict the [agreed duplicate rule](spec.md). The exit status alone hides the loss.

**L2 · Trace.** [main](preview.py) takes stdin at lines 15–22. The call to `preview` reaches [load](../demo/importer.py) at lines 5–6. The dictionary for this row has one `id` key whose value is `2`. The first value is gone before `preview.py:9` selects IDs. The guard sees a nonempty ID. With no records, no ID fails the guard.

For `name,id` then `A,7` and `B` the missing second field becomes `None`. For `B,` it is an empty string. The guard at lines 10–11 raises in either case. `main` emits `missing id` to stderr and exits 1 with empty stdout. No `7` is printed. [Preview.test_missing_id](check_preview.py) checks the exception. The [process check](../../../scripts/test_project_entry.py) checks the output boundary too. Removing the guard still passes the order test. A confident reader with only that test lacks evidence for this path.

**L3 · Trade-off.** Buffering the preview avoids exposing early results when a later row is invalid. It costs memory and time to first output. For large files an agreed, visibly provisional preview with a way to retract it might justify streaming. Under the current no-partial-output requirement, keep the result private until validation succeeds.

**L4 · Maintenance.** Inspect parsed field names in `load` before mapping rows. An iterator that yields `id,id` and fails on the next read catches late validation. A duplicate header alone catches a row-loop-only check. Keep a distinct-header control and preserve order. Check whether the caller catches the new error without losing old data. Compare [Duplicates.test_before_reading_data](../essential/check_import.py) and the [simulated caller](../essential/handoff.md#combined-review). The desktop behavior remains unknown.

**Feedback example.** If the developer predicts two IDs because the CSV has two fields, the input count is right. Ask them to sketch the dictionary returned to the caller, then predict the result for `id,"id"`. Give credit only for the reasoning they supply.

## Diagnose a change

**L1 · Outcome.** The agreed order is 7, 2, 5. The changed copy returns 2, 5, 7. Exit 0 alone cannot localize a sorting step.

**L2 · Trace.** Compare the same input on either side of the [caller](preview.py). Use the [operator probe](../../../scripts/test_debugging.py) at lines 44–64. The letters below refer to the local preview exercise.

| Case | Loader IDs | Direct preview | Terminal |
| --- | --- | --- | --- |
| A · original | 7, 2, 5 | 7, 2, 5 | 7, 2, 5 |
| B · changed caller | 7, 2, 5 | 2, 5, 7 | 2, 5, 7 |
| Renderer alone changes order · prediction | 7, 2, 5 | 7, 2, 5 | 2, 5, 7 |

The first observed divergence is inside `preview`. In B the return at line 12 sorts the IDs. Sorting only in the renderer would leave the direct preview in input order. The same Git base can contain different working bytes. Compare the exact inputs before transferring any conclusion.

**L3 · Trade-off.** A fast loader test isolates record handling. It misses ordering in the caller and output code. Keep a [process regression](check_order.py) that checks the clerk's actual output. If it fails, use the cheaper boundary checks to narrow the cause. Reconsider the cost if this ceases to be the supported entry point.

**L4 · Maintenance.** A possible test uses `7, 2, 7, 05`. Assert all four strings in order. Sorting yields `05, 2, 7, 7`. Dropping the final row would give only three. In the [separate repair](../../../scripts/test_debugging.py) at lines 66–77 the operator rechecks B, removes only the sort and repeats loader, caller and process checks. The existing print failure stays open. If the evidence stops distinguishing causes, stop and request the first missing boundary observation.

**Feedback example.** If the learner proposes editing the parser immediately, ask which observed boundary first violated order and what would disprove the proposal. A good answer identifies a next check and its limits. Reading this answer proves no maintenance ability.

**Transfer.** In the [other diagnosis](../../playbook/diagnose.md#a-failed-windows-launch), run 71, attempt 2, job 14, step 4, log line 3 establishes a missing import symptom. Compare the exact failing artifact's complete contents with the effective runtime search locations. Neither is supplied. Keep the cause open. Another attempt needs its own records, even at the same revision.
