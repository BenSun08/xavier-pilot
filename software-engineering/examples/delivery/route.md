# Ledger export · synthetic delivery record

This is an invented project. Each row describes a saved observation. No step calls a host. Keep the [Orchard hold](../essential/handoff.md) separate.

**L1.** Let an editor export the selected record. A viewer must receive no bytes. On failure keep the prior version usable. A one-line permission change makes this high risk (E05). A label-only control leaves access unchanged and needs its focused display check plus the project's ordinary checks.

## Two checkpoints

Use the full IDs in [evidence](evidence.json) and reopen the [independent conditions](current.json) for each checkpoint. B, E and C abbreviate the base, export head and tested merge revision respectively. The evidence covers the single change from B to E with a clean worktree. All integration, review and owner observations below cover exactly that change and C. The two actions represent different moments. The later evidence cannot be assumed at push time.

| Step | Saved Ledger observation | Decision in this exercise |
| --- | --- | --- |
| Commit | A local-only grant covers L1 on branch `export`. Only the export guard and its access tests differ from B. The index matches the tested bytes. L1 editor gets record 7, viewer gets zero bytes and restoring B denies both. No unrelated changes or hook effects. | The focused commit produced E. Worktree clean. Preserve B for recovery. |
| Push | Established `origin/export` at B. Only E is outgoing. Fast-forward, branch policy met, current push grant, no production trigger. A reviewed follow-up can restore the guard. | The remote ref was observed at E. This says nothing about merging. |
| PR | Separate draft and publication permission for the internal review audience. No existing PR, deployment hook or additional changes. | PR 27 shows E into `origin/main` at B. The only automatic effect is the approved test workflow. |
| CI | Required checks on C are `access` and `restore`. Run 91 attempt 2 passed both. Inspect the [first attempt and baseline](#prior-failures-and-findings) too. | Current checks accounted for under the retry rule. No blanket claim of a green baseline. |
| Review | Fresh independent task review of the guard, package review of guard and tests, and feature review of export through the caller all cover E against B and the combined result C. Required human review recorded. | No open high or critical defect, unresolved medium or material evidence gap. A naming suggestion remains optional. |
| Merge | Owner accepted L1 and confirmed the required explanation on this candidate. Policy allows PR 27 with these reviews and CI. Merge grant current. Rechecked B, E, C and downstream jobs. No production trigger. Recovery is a reviewed revert. | The simulated destination `origin/main` contains C. Post-merge access and restore checks passed. |
| Release | Internal build `ledger-27` from C passed a manifest comparison. Internal channel only, verified previous build `ledger-26` retained. The owner separately approved the internal release. | Internal registry observation matched `ledger-27`. Public release lacks explicit approval and stays on hold. |
| Deploy | Separate test deployment grant for `demo/ledger` to `ledger-test` only. No data migration. Stop on the first smoke failure. Previous build available. | Operation D27 finished. Both test nodes reported `ledger-27`. The editor and viewer probes passed on both at +1 and +5 minutes. No production or longer-term health claim. |

## Prior failures and findings

- **Baseline P4.** The same optional print check on B and C reported an existing font mismatch on the same image. Keep the gap visible. It is outside L1. A new denial failure would stop delivery and need separate investigation.
- **Intermittent CI.** At run 91 attempt 1, job 4 step 2, the runner disappeared before restore ran. Access passed. The recorded policy permits one replacement run after a confirmed runner loss, within ten minutes. The operator verified termination, obtained retry authority and kept attempt 1. Attempt 2 at +4 minutes consumed the allowance. No further retry. An unexplained failure or an actual restore failure stays open even after a pass.
- **E08.** In a separate adverse review, F8 reports that a viewer exporting record 7 received its contents at `export.py:18`. The author disputes the role in the capture. Preserve both accounts and request the role trace for that exact build. Hold acceptance and merge while this high finding is unresolved, even with passing CI. No reply or thread resolution. In the successful path only the naming suggestion was reported.

## Change one condition

The [blocked conditions](blocked.json) change only the merge trigger to `ledger-live`. Push retains its own result. Neither merge nor direct production deployment is covered. A different control attaches that trigger to push alone. Reassess that action before publishing any ref. If push is withheld, any dependent PR or merge lacks its prerequisite. Never use a hypothetical later result to skip a step.

With E unchanged, a different staged snapshot or base invalidates affected conclusions. Changing just run 91's attempt invalidates the CI observation for merge. Editing the guard after review (E14) requires a new candidate, tests and review. Confirm any required owner decisions again for changed scope. Losing the comprehension record holds merge until the owner confirms it or explicitly waives that requirement.
