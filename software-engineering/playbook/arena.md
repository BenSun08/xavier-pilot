# Arena · 比较已有方案

> $xavier-arena Compare the two supplied designs under the same constraints. Read only. / 只读比较这两份现有设计，列出取舍和还需核实的证据。

Use [Arena](../skills/xavier-arena/SKILL.md) in isolation. With live permission to inspect these synthetic records, answer the [question](../examples/arena/request.json) in chat. Do not write a prototype, initialize Git, generate candidates, run a patch or start an agent. If reading is revoked, stop. If the common starting point or requirements are missing, request them before comparing.

## Before Git

The [draft and both proposals](../examples/arena/design.json) predate a repository. Dana's [common basis](../examples/arena/basis.json) allows **12 minutes and 50 cents per candidate**. Under the same tabletop procedure, D requires rejecting `id,id` before emitting a record for `7,2`. O requires both valid rows in order, `7,A` then `2,B`. The check labels D and O refer to requirements. Candidate letters identify alternatives within a comparison.

| Anonymous design | D | O | Review cost | Trade-off |
| --- | --- | --- | --- | --- |
| A scans once | Identifies column 2 | Keeps both rows | 8 min, 0 cents | Pinpoints the repeated name |
| B compares counts | Rejects 1 distinct name among 2 fields | Keeps both rows | 6 min, 0 cents | Meets the contract with less review time |

Both pass the [supplied walkthrough](../examples/arena/evidence.json). [Rae saw B then A](../examples/arena/judgments.json), with authors hidden, and preferred A for its diagnostic. The **decisive unknown** is whether the caller uses a column number. The cheapest check is to compare both messages with the caller contract. Ask for that contract if absent. If it discards the number, reconsider the extra work. The recommendation says nothing about runtime.

[Lin saw A then B](../examples/arena/split.json) and preferred B. Both opinions remain visible and the choice stays open. With A alone, critique the proposed diagnostic and ask for a second comparable candidate before ranking.

## When nobody qualifies

The [second group](../examples/arena/alternatives.json) uses the same specification. Inspect the [checks and costs](../examples/arena/limits.json) before reading the [empty ranking](../examples/arena/unranked.json).

| Candidate | Why excluded | Smallest useful next evidence |
| --- | --- | --- |
| C | The second assignment overwrites 7 with 2 | A revised design with rejection before the first record |
| D | All columns are reported but 13 minutes exceeds 12 | A new evaluation within the existing ceiling |
| E | Only the older tabletop procedure was supplied | D and O under the agreed v2 conditions |
| H combines C and D | No checks or costs for H | Check early rejection and valid order on H itself, then record cost and obtain fresh judgment |

H has a new identity. Reusing the parent’s locator or the same observation under another name cannot establish a fresh check. No parent approval transfers. If a new H fails on valid rows, retain the regression even when duplicate rejection succeeds.

先核对共同起点、硬性条件、时间和费用，再看匿名评议。超预算、缺少必要证据、评估口径不同的方案都保留在记录里。有分歧或只有一个合格方案时暂不选择。混合方案要单独验证。缺少检查器时可人工核对原始材料，并注明未做确定性重放。

## Separate code comparison

The [synthetic code base](../examples/arena/code.json) pins the clean revision for both [proposed guards](../examples/arena/patches.json). In this example, the caller passes a list of string fields before an order-preserving loop. Compare [source inspection](../examples/arena/code-basis.json) with [its evidence](../examples/arena/code-evidence.json). X checks a set, Y scans each preceding slice. Both reject a repeated name. [Rae prefers X](../examples/arena/code-judgments.json) because it avoids rebuilding prefixes. Y can stop early. Count the preceding elements at the supported maximum width for a header of all distinct names before drawing a performance conclusion. No code ran.

## Operator check

From the repository root run the offline reader. It writes nothing. The locators describe lines from the supplied synthetic observations. The reader never opens them.

```sh
D=software-engineering/examples/arena
for views in judgments split; do
  python3 -B scripts/analysis.py assess arena/v1 request="$D/request.json" target="$D/design.json" basis="$D/basis.json" evidence="$D/evidence.json" judgments="$D/$views.json"
done
python3 -B scripts/analysis.py assess arena/v1 request="$D/request.json" target="$D/alternatives.json" basis="$D/basis.json" evidence="$D/limits.json" judgments="$D/unranked.json"
python3 -B scripts/analysis.py assess arena/v1 request="$D/request.json" target="$D/code.json" patches="$D/patches.json" basis="$D/code-basis.json" evidence="$D/code-evidence.json" judgments="$D/code-judgments.json"
```

Expect `RECOMMEND` with focus A, `OPEN`, `OPEN`, then `RECOMMEND` with focus X. For details use [archive and replay](impact.md#replay-an-analysis) with the same roles. Only archive includes the input text, exclusions, gaps and every judgment. Use sanitized synthetic records.

**How to check identities.** Use the [canonical digest](../../scripts/evidence.py). Candidate labels are single uppercase letters. Each candidate ID covers a JSON object with `start` and `content`. The start is the target excluding the list of designs, or the whole code target. The basis ID covers the complete basis. Each judgment's comparison ID covers all named inputs except `judgments`. In a new comparison, empty rows and reviews let the operator inspect candidate and basis IDs. After adding the actual observations, use the new comparison ID for the blind review. List hybrids after both parents. Reopen the ranking on evidence or content changes. A changed review also makes the old archive stale.

Run `python3 -B scripts/test_arena.py -v` for missing proof, stale judgments, a new hybrid, over-budget cases and embedded commands. Supply a distinct observation and source line for each required check. The reader conservatively flags repeated wording after case and whitespace normalization, even under another label or without the old locator. It cannot authenticate authorship, blinding or the truth of a record.
