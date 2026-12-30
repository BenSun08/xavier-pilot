# Learn from delivery · 复盘交付

Use the [standalone retrospective](../skills/xavier-retrospective/SKILL.md) with its local rules. The examples are synthetic. A retrospective can be brief or detailed. Neither form starts a repair, changes policy, writes a note elsewhere or schedules work.

## Choose the depth

> $xavier-retrospective Give me a short note on D27. / 简短复盘 D27，保留未解决的问题。

The [routine note](../examples/retrospective/ledger.md#routine-note) records the test target, observed access checks and the existing print failure. One successful rollout gives no reason to change the release procedure.

> $xavier-retrospective Why did the editor still lack export after R28? Review only. / 只做复盘。回滚成功后，为什么编辑仍无法导出？

Read the [incident review](../examples/retrospective/ledger.md#incident-review) against the [original timeline](../examples/delivery/incident.md). The previous version intentionally denies export to both roles. Separate the project regression, competing explanations and the reusable handoff idea. If the rollback record is missing, leave recovery open. Restore that record and recheck the specific target before crediting recovery.

回滚使旧版本恢复可用。旧版本本来就不允许导出。新版本的编辑请求为何出错仍未查明。保留失败和人为干预记录，把项目修复交给获得授权的实施任务。交接方式是否值得改进，需要另行比较。

## Count episodes

> I have three failure logs. Did the problem recur? / 三份失败日志，究竟发生了几次故障？

Compare the [Orchard receipts](../examples/retrospective/recurrence.md) with the [maintenance limits](pilot.md#compare-verification-snapshots). Two processes failed with an observed recovery in between. One copied log adds no episode. Without the receipts, keep the count open. Do not infer a cause or authorize a fix from the alert alone.

打印失败在基线就存在。顺序错误是新增回归。先恢复、再引入同一改动，第二次执行确实失败，才有独立的复发证据。只复制日志不会增加次数。

## Operator check

The operator can run these checks from the repository root. Only the separate test fixture changes a temporary project. The reader works from the results alone.

```sh
python3 -B scripts/test_retrospective.py -v
python3 -B scripts/test_debugging.py -v
python3 -B scripts/test_essential.py Essential.test_one_role_at_a_time
```

Compare the two review depths and the permission boundary by hand with only the isolated role, local rules and supplied records. Check that the routine note stays short, recovery preserves the failure, the two explanations remain open and a copied capture cannot settle recurrence. No host behavior or improvement is measured.
