# Interrogate · 复核一条已有发现

> $xavier-interrogate Check F1 against the supplied records only. Does another observation reproduce the loss? / 只读复核 F1，是否有独立观察能复现丢值？

Use [Interrogate](../skills/xavier-interrogate/SKILL.md) alone. The request permits reading the listed synthetic records and replying in chat. No execution, edits, issue changes, thread resolution or push. Without an existing finding, stop and request it. With revoked read permission, do not reopen the files.

## Keep the claim fixed

[Target](../examples/finding/target.json) is the clean synthetic PR 7 head at forty `a` characters, with its own base. The loader artifact is the SHA-256 of the [source excerpt](../examples/demo/importer.py). The [finding](../examples/finding/loss-finding.json) binds its [agreement](../examples/finding/loss-agreement.json) and [source](../examples/finding/loss-source.json) by the [canonical JSON digest](../../scripts/evidence.py). The agreement and captures bind the full target the same way.

**F1 · High · AC1.** At line 6 the dictionary mapping can overwrite an earlier value. On `id,id` followed by `7,2`, the [agreed rule](../examples/essential/brief.md#expected-behavior-and-open-choice) here requires duplicate rejection. Jo's observation reports only `id=2`. A green order test cannot settle that risk. The grouping preserves **F2** at line 11, where the caller passes the loader onward. F1's outcome says nothing about what that window displays. Record a cosmetic naming suggestion separately.

| Evidence for F1 | Result | Reason |
| --- | --- | --- |
| [Separate capture](../examples/finding/loss-observations.json) by Lin | REPRODUCED | Run r2 on the same source, environment, input, method and location shows the same loss at line 2 |
| [Another path](../examples/finding/copy.json) and new IDs | UNCONFIRMED | The log is Jo's original |
| [Other revision](../examples/finding/other-revision.json) | UNCONFIRMED | Only the captured target digest changes, for a revision of forty `c` characters |
| Lin reads Jo's log in a fresh review, or Kim rechecks Kim's own work | UNCONFIRMED | A reader is not a second observer. Self-review cannot supply the independent observation |
| Missing environment, other build or different exception | UNCONFIRMED | Identify the missing condition or recover a matched trace |

**F3 · AC2 · negative control.** A [report](../examples/finding/order-source.json) alleges reversed order. The [separate probe](../examples/finding/order-observations.json) shows both complete rows in their input order at `order.log#L2`. This rules out [F3](../examples/finding/order-finding.json) under the [specified conditions](../examples/finding/order-agreement.json) only. This is a different claim from F1. A pass against an actual contradictory failure would leave the question open.

**Decision.** Keep acceptance and merge on hold for the unresolved loss, whether reproduced or still missing confirmation. Obtain the independent observation or route the verified defect for a separately authorized repair. After a code change, reopen the evidence and required review on that exact candidate. The previous approval remains historical. No outcome closes a thread.

同一份日志改名后仍只有一份证据。独立审查能指出问题，独立复现还需要同一目标上的新观察。即使已复现，也不自动修复或关闭讨论。没有检查器时按原始记录逐项人工核对，注明未执行确定性重放。

## Operator check

The operator may run the offline comparison from the repository root. Each record includes the supplied log lines. A locator names a line in that capture and is never opened as a file. Identity, actual independence and the truth of the original statements still need external corroboration.

```sh
D=software-engineering/examples/finding
for evidence in loss-observations copy other-revision; do
  python3 -B scripts/analysis.py assess interrogate/v1 request="$D/request.json" target="$D/target.json" agreement="$D/loss-agreement.json" finding="$D/loss-finding.json" source="$D/loss-source.json" observations="$D/$evidence.json"
done
python3 -B scripts/analysis.py assess interrogate/v1 request="$D/request.json" target="$D/target.json" agreement="$D/order-agreement.json" finding="$D/order-finding.json" source="$D/order-source.json" observations="$D/order-observations.json"
```

Expect `REPRODUCED`, `UNCONFIRMED`, `UNCONFIRMED`, `RULED_OUT`. Use [archive and replay](impact.md#replay-an-analysis) with the same six roles for the locations, gaps, conditions and evidence. The first attempt is the independent test. Keep retries numbered in order. They cannot supply another first attempt or remove a supported failure. A later exact copy with a changed path is listed in `duplicates` and adds no retry. Conflicting attributions or a complete copied log embedded in the witness leave confirmation open.

Before ruling out a report, match each retry's stated pass to its cited line and the original conditions. A missing line, contradictory capture or mismatched build leaves the question open. A supported first failure still stands after a passing retry.

Run `python3 -B scripts/test_interrogate.py -v` for the public cases, two local loader controls on an isolated copy, altered inputs, retries and a rehashed false result. The controls exercise the local interpreter only. They cannot establish real reviewer or observer independence.
