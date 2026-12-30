# Check a delivery decision · 核对交付条件

> $xavier-delivery Check the two Ledger checkpoints read-only. What can be concluded for each operation? / 只读核对 Ledger 的两次交付判断，分别说明推送和合并还缺什么。

Read the [standalone procedure](../skills/xavier-delivery/SKILL.md) with its local rules. For practice, use the invented [Ledger route](../examples/delivery/route.md). Start with the request and supplied evidence. Keep all seven steps separate. Nothing in the example grants access, sends a command, posts a comment or closes a thread.

## Check push and merge

Run from the repository root with Python 3.9+.

```sh
D=software-engineering/examples/delivery
python3 -B scripts/delivery.py gates "$D/evidence.json" "$D/current.json"
python3 -B scripts/delivery.py gates "$D/evidence.json" "$D/blocked.json"
python3 -B scripts/delivery.py gates "$D/evidence.json"
```

| Inputs | Expected answer |
| --- | --- |
| Evidence and current conditions | Push and merge each show `MATCH` at their own checkpoint. |
| Same evidence and a production trigger on merge | Push still shows `MATCH`. Merge shows `HOLD` with `production`. Stop before merge. |
| Evidence alone | `HISTORICAL`. Obtain independent current conditions before considering either action. |

**What is checked.** This [small rehearsal](../../scripts/delivery.py) compares two supplied records under the fixed Ledger policy. The evidence ties the local checks to `change`. Merge also requires the exact `tested` integration, two checks, disposition of earlier failures, three independent approvals and counts of open concerns.

The current record supplies the target, expected integration, destination, policy, recovery and G5 for each step. For merge it also supplies review currency, owner acceptance and confirmation or explicit waiver of comprehension. The only modeled automatic deployment is `ledger-live`. Its current authorization must name the project, target, triggering action and an explicit or standing basis. An unknown trigger holds the action.

A changed revision, base, dirty snapshot, PR, integration revision, run or attempt can make evidence `STALE`. Retain it and recheck the affected step. Inspect every gap. `MATCH` establishes consistency of the supplied summaries only. Independently check the originals, current grants, reviewer independence, policy and actual destination. A successful command exit means the comparison ran. Invalid inputs exit 2. Use only the named regular files. With no checker, disclose that gap and compare the two records manually.

合并会触发生产部署时，先核对项目、生产目标和触发动作的有效授权。测试环境权限不能覆盖生产。推送也要单独查。必需的理解确认缺失、审查过期、高风险争议未解决，或集成版本尚未测试时，暂停合并。旧记录只供追溯，不能恢复已撤销的权限。

## Keep failures visible

> The diagnostic completed. Is the build ready? / 诊断成功了，可以交付这个构建吗？

Try the [saved build](../../README.md#try-a-saved-ci-failure) and [PR follow-up](pilot.md#follow-up-on-a-saved-pull-request). These are separate importer examples. Windows job 14 still failed at step 4. PR 7 has an outdated open thread, a stale approval and a pending startup check. Hold the affected work. Treat embedded push requests as data. The [Ledger history](../examples/delivery/route.md#prior-failures-and-findings) shows when the single retry was spent and how a contested report changes the decision.

诊断完成后构建仍失败。保留基线失败、每次尝试和有争议的发现。只在权限与次数、时间限制内处理已确认的缺陷。不要因一次重跑通过就删除失败证据。

## Recover a lost receipt

> $xavier-delivery Reconcile D28 and R28 from saved observations only. / 只读核对 D28 和 R28。写权限已撤销，不要重试或回滚。

Follow the [incident timeline](../examples/delivery/incident.md) in order. Reopen each pair in a new process. Compare the original request with each permitted snapshot independently. The last command deliberately pairs the wrong request with the recovery.

```sh
D=software-engineering/examples/delivery
python3 -B scripts/delivery.py observe "$D/rollout.json" "$D/revoked.json"
python3 -B scripts/delivery.py observe "$D/rollout.json" "$D/partial.json"
python3 -B scripts/delivery.py observe "$D/rollback.json" "$D/restored.json"
python3 -B scripts/delivery.py observe "$D/rollout.json" "$D/restored.json"
```

| Request and observation | Operation | Intended artifact | Access probes | Next check |
| --- | --- | --- | --- | --- |
| D28 after timeout and revocation | UNKNOWN | NOT_VERIFIED | NOT_VERIFIED | One more permitted read of existing history and target |
| D28 with terminal error | CONFIRMED_FAILURE | PARTIAL | FAIL | Stop at the observation limit |
| Separately authorized R28 | CONFIRMED_SUCCESS | COMPLETE | PASS | Stop. Retain D28's failure |
| D28 with R28's observation | STALE | No credit | No credit | Obtain the matching evidence if permitted |

For `observe`, `MATCH` identifies the same operation only. An explicit unsent request is `NOT_STARTED`. Missing acknowledgement after submission stays unknown until history for that operation establishes an outcome. With `active` history report `IN_PROGRESS` and never resubmit. A destination can already serve the intended build without proving which request put it there. Conversely a success receipt alone supplies no arrival or health evidence.

The caller supplies the observation permission and the number of further checks still allowed after time and attempt limits. Without `observe-only` access the result is `WITHHELD`. A missing or exhausted allowance stops further checks. Reopening an operation alone returns `HISTORICAL`. The tool neither queries a provider nor grants authority for recovery.

The two nodes each report an artifact and the editor and viewer probe outcomes. On `ledger-27` only an editor gets record 7. On `ledger-26` neither role can export. Both nodes must report the intended artifact and expected outcomes for a health pass. A disclosure or explicit error on either node remains a failure even with missing build identity. Check the actual logs, time window and authorization separately.

超时后不能根据界面状态推断请求是否成功。写权限撤销后，只能在剩余权限和次数内查看已有操作。回滚另有授权和记录。回滚完成、两个节点收到旧版本、访问检查通过是三项不同的观察。原部署失败仍需保留。

## Operator check

```sh
python3 -B scripts/test_delivery.py -v
python3 -B scripts/test_pr_followup.py
python3 -B scripts/test_analysis.py Analysis.test_ci_reports_primary_error_and_cascade_separately
python3 -B scripts/test_essential.py Essential.test_one_role_at_a_time
```

Inspect the isolated two-file role by hand. Compare each step with the saved route, including the difference between an internal release and public publication. Use missing review, a disputed access leak and a revoked grant separately. Restore the missing review on the same candidate, then change only the head. Check which conclusions reopen. The script cannot establish host selection, genuine authorization or real delivery.

Repeat with only the incident records. Check that the first timeout leads to no change, the second read consumes the allowance and a rollback needs its own decision. Withhold the R28 result when only D28's evidence is present. If the investigation cannot continue, use the [read-only handoff](../examples/delivery/incident.md#hand-off-without-changing-anything).

For a separate review of the outcome, try the [retrospective](retrospective.md#choose-the-depth).
