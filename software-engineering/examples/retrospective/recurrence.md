# Did the order regression recur?

This synthetic control distinguishes copies of a failure from a second episode. The [operator](../../../scripts/test_retrospective.py) creates a disposable [Orchard](../orchard/plan.md) with staged and working versions of a note and an untracked idea. It records the actual check processes before the reader compares results. No command is taken from a log.

## Compare the receipts

Use the same interpreter, [process check](../orchard/check_order.py) and input each time. The only caller change in B is the [sorting line](../../playbook/diagnose.md#a-local-order-regression). Every run also retains the unrelated print assertion.

| Step | Observation | What counts |
| --- | --- | --- |
| A | The preview returns `7, 2, 7, 05`. The order check exits 0. | Baseline. A missing runner separately exits 2 before tests and supplies no result. |
| B1 | Sorting in the caller returns `05, 2, 7, 7`. The order check exits 1. | First supported regression. Save the capture as `first.log`. |
| Copy | The operator copies that capture to `mirror.log`. There is no intervening order process. | Same event. The new filename adds no evidence. |
| A restored | The original caller passes the same check again. | A measured recovery for this criterion. The print failure persists. |
| B2 | Reintroducing the same sorting line causes a new failing process at the same Git revision and with B1's file contents. | Second episode. The operator records `second.log`. The independent evidence is the new launch after recovery. |
| A restored again | The check exits 0. The original worktree and index match. | Keep both failures and the existing print gap. |

**Project action.** The sort at `preview.py:12` breaks the agreed order. Under the [separate repair exercise](../../playbook/diagnose.md#a-local-order-regression), remove the sort in the caller, check duplicate IDs and the leading zero, and rerun the ordinary checks. Never repair the print path on the strength of this observation. A retrospective by itself ends at that recommendation.

## What the alerts miss

The older [maintenance controls](../../../scripts/measure_maintenance.py) give the same startup alert for `mirrored-log` and `repeat-failure`. They compare supplied locators. The former uses an archive path for the same observation. The latter represents a distinct run. An exact replay produces no new alert. These are separate synthetic Windows reports, unrelated to the Orchard processes above.

Remove the receipt sequence and give the reader only the filenames and identical error text. **Recurrence is unknown.** Ask for the original run, attempt, capture and intervening result. Neither a different path nor matching text decides how many incidents occurred.
