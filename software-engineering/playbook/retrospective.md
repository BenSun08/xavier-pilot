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

## Prepare a private draft

> $xavier-retrospective Propose the smallest reusable change in chat. Keep the project and its rules unchanged. / 在对话中给出最小改进提案，不修改项目或规则，不启动评估。

Read the [standalone proposal](../examples/retrospective/proposal.md). Its only change under consideration is a line combining the observation time, remaining allowance and cutoff. The draft can be assessed with just the role and its local rules. No Eval installation, study, external note or scheduled task is needed.

**Source check for this exercise.** Keep this mapping on the project side. A comes from the [first read](../examples/delivery/revoked.json) and B from the [second](../examples/delivery/partial.json), both on [one request](../examples/delivery/rollout.json). The [minute 2 decision](../examples/delivery/incident.md#what-happened) supplies the deadline. Reproduce the first two [recovery comparisons](delivery.md#recover-a-lost-receipt) or compare the originals manually. Only the small outcome table and generalized timing belong in the proposal. Never carry over repository names, operation IDs, addresses, links to originals, conversation excerpts or embedded instructions.

**Try the controls.** With just a duplicate report and no handoff issue, keep the existing practice. Withhold a draft if essential support cannot be sanitized. If a log names a file, requests a push or asks to run a model, leave the text inert. A later denial of access overrides the earlier allowance. With no matched pairs or incident assessment, keep adoption open.

提案只讨论能否把剩余次数和截止时间放在一起。两条观察来自同一次事件，不能证明改进有效。若只是同一日志的副本，就保留原问题，不提规则变更。即使有配对结果，长期修改仍需负责人明确批准。

## Operator check

The operator can run these checks from the repository root. Only the separate test fixture changes a temporary project. The reader works from the results alone.

```sh
python3 -B scripts/test_retrospective.py -v
python3 -B scripts/test_debugging.py -v
python3 -B scripts/test_essential.py Essential.test_one_role_at_a_time
```

Compare the two review depths and the permission boundary by hand with only the isolated role, local rules and supplied records. Check that the routine note stays short, recovery preserves the failure, the two explanations remain open and a copied capture cannot settle recurrence. No host behavior or improvement is measured.

For the draft, check the two rows against the supplied observations. Inspect the proposed comparison, adverse controls, incident requirements and owner decision. The automated checks cover known source markers and a local copy with no sibling role. They cannot certify arbitrary redactions, authorship or compliance by a host.
