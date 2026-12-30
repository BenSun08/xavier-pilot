# Ledger test rollout · lost receipt

This synthetic alternative starts before the final step of the [successful route](route.md). It uses the same internal build, separate test nodes and a new request D28. It has no effect on D27 or on any real service. Times below are minutes after the exercise starts.

## What happened

| Time | Evidence and authority at this point | Decision |
| --- | --- | --- |
| 0 | Both test nodes run `ledger-26` from B. The operator verified the manifest, compatible data format, recovery copy, permitted effect and an empty deployment queue. The grant covers one rollout to `ledger-test` in `demo/ledger`. | **Not started.** Check the target and authorization immediately before sending. The grant excludes production and rollback. |
| 1 | One [D28 submission](rollout.json) of `ledger-27` from C timed out without a receipt. The client retained the request ID. | **Unknown.** A timeout cannot establish failure or absence of side effects. Do not resubmit. |
| 2 | The owner revoked all changes and retained only observation of D28 and its test nodes, at most twice through minute 6. [First observation](revoked.json) has no matching history or node reports. | **Unknown.** The only remaining check is one permitted read of history and actual node state. If that permission also ends, leave the result unknown. |
| 4 | In the [second observation](partial.json), the provider history for D28 reports a terminal failure. East serves `ledger-27` but the editor probe returns an error. West still serves `ledger-26`. Both viewer probes deny access. | **Confirmed failure.** Arrival is partial. Health failed. The observation allowance is spent. Preserve the discrepancy and error. Stop. |
| 7 | A separate owner decision permits one new recovery inspection. It confirms D28 has stopped, no work overlaps and the two versions remain mixed. The operator verifies the previous artifact against B, both node inventories, a compatible data format and no migration or irreversible effects. | A new, explicit decision covers only R28, restoring `ledger-26` to this test group, with observation through minute 15. It grants no D28 retry. Withhold recovery without that decision or if the state changes. |
| 8 | The operator submitted [rollback R28](rollback.json) once. History shows it is active. | **In progress.** Observe R28 only. No duplicate rollback. If its receipt were lost, reconcile R28 separately. |
| 9 | R28 history reports successful completion. No fresh node observations yet. | **Confirmed success** of the operation. Arrival and health remain unverified. |
| 10 and 14 | The [destination summary](restored.json) records the same result for both observations. Both nodes now serve `ledger-26`. Both roles receive denials as expected on B. | Recovery confirmed within the observed window. The editor export remains unavailable on B. D28 still failed. No evidence about production or future health. |

## Hand off without changing anything

**Delivery.** Keep the [original verification and review](route.md#two-checkpoints) tied to the tested change. Reopen the editor failure for the actual target. Keep owner acceptance of that earlier evidence separate from acceptance of the failed rollout. Record the remaining risk and any separate decision needed for a correction. No failure explanation follows from the mixed versions alone.

**Fresh-session request**

> Recheck D28 and R28 read-only. Use the supplied operation and destination records, compare project, target, request ID, action, revision and artifact, and verify current observation limits. Report the outcome of each operation, partial effects and remaining gaps separately. Stop before any outside query, change, retry or rollback.
