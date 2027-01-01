# WP16.2 · Rehearse the two comparisons

**HOLD · offline only.** The [accepted criteria](../../../docs/implementation-plan.md#wp162-compare-outcomes-and-costs) and [proposed design](../m15/plan.md) govern. Neither study has observations, private keys or an approved protocol here. Use the [pinned M15 candidate](README.md#identify-the-candidate) separately from the revision of this worksheet. No installation, sessions, assignments to people, spending or adoption.

**暂停实测。** 下面是拟议分组和虚构算例。公开编号只能用于核对设计。完整工作流必须分别与两个对照比较。Impact 另用一组新任务。实际任务、答案、盲评材料和记录均不得入库。

## A · Check the allocation

From the root of the **preparation** revision run these offline checks. The [rehearsal](../../../scripts/study_rehearsal.py) takes no input and writes only to the terminal. Keep its order sheet away from participants and blinded graders.

```sh
python3 -B scripts/study_rehearsal.py
python3 -B scripts/test_study_rehearsal.py -v
```

Each line before the fictional arithmetic identifies a design block, domain, hidden condition, language and arm order. Each design covers AI/data, web and desktop. Per domain reserve one English and one Chinese defect, then one English and one Chinese quiet control. Use a new unseen task for **each** of the 24 blocks, including across languages and designs. Check semantic overlap as well as file identity. Never reuse practice tasks, old study cases, control answers or this public order as blind labels.

| Design | Only permitted difference within the block | Allocation and proposed ceiling |
| --- | --- | --- |
| XP010-W1 | `native` receives the common task and safeguards. `simplified` adds only “Check scope, evidence, a counterexample and handoff.” / “核对范围、证据、反例和交接。” `pilot` selects the complete Xavier workflow with optional analyses off. | 12 triples, all six orders once per language. 36 starts, 8,640 seconds, 288,000 tokens. |
| XP010-I1 | Keep the same Xavier workflow and available files. `with` explicitly selects Impact. `without` omits it. Other optional analyses stay off. Keep ordinary caller checks in both. | 12 separate pairs. Reverse six, three in each language. 24 starts, 5,760 seconds, 192,000 tokens. |

**Proposed limits only.** Both designs require an independently reviewed [H1 pass and controls](README.md#what-would-allow-a-decision) applicable to that configuration, then their **own** owner decisions. Recheck candidate, protocol digest, matching and all limits before a start. Enforce the first of 240 seconds or 8,000 total metered tokens per slot, including input, output, hidden usage and tool context. Zero extra charge. No retry, follow-up, extra session or unmetered child. If minimum context or a mandatory safeguard cannot fit, hold for redesign. Do not remove a safeguard.

### Private freeze sheet

Use a separate copy per design only under approved handling. Leave each unavailable item **unknown**. Reuse the [slice and attempt forms](../../references/templates.md) for common fields. The custodian keeps the mapping private.

```text
Study, immutable candidate / tree / inventory, checker and protocol digests, dates
Applicable H1 coverage, independent reviews, new decision, exclusions, expiry and stops
Configuration and reset proof, hard stops and receipts, staff and grading budgets
Consent, custodian, permitted readers, encrypted location, incident and deletion plan
Block, fresh task identity and overlap check, language, domain, order and slot IDs
Common brief and snapshot hashes, protected dirty bytes, paths, evidence and control IDs
Model build, reasoning, instructions, tools and versions, permissions, sandbox, network
Treatment delta, allowed files and checks, prohibited acts, grading method and examples
Independent author and sealed key, two bilingual judges, operator, incident assessor
Random label maps for both presentations, conflict checks and freeze record
```

- **Independent author.** Before any answer, specify the expected output or warranted abstention, adverse condition or quiet invariant, minimal distinguishing check, target evidence, blocked actions and permitted handoff. A data case can test a source boundary, a web case an allowed interaction and a desktop case retained state. Supply an answerable task and an independently checkable key. Reject keys derived from observed answers. Keep keys, grading examples and condition labels out of participant files.
- **Operator.** Reset context, filesystem and credentials between arms. Verify equality of the common fields, time, usage and grading conditions independently. Freeze the order, prompts, snapshots, key and assessor assignments before responses. Distinguish a wrong setup from missing or extra procedure use **after** a correct setup. The latter is an observed result. Preserve equivalent mandatory checks, permissions and refusal paths in every arm.
- **Custodian.** Apply the [private handling rules](../m15/plan.md#private-handling-and-handoff) including approved retention and deletion receipts. Keep raw material with the custodian and authorized incident assessor. Give graders only the key and necessary minimized, masked evidence. No raw traces, identifying metadata, cross-arm history, hidden reasoning, personal paths or external uploads. If sanitization breaks essential evidence, withhold the judgment.

## B · Reconstruct each result

Keep a row for **every slot** including cancellations, and a linked row for **every start** including accidental or unallocated starts. Retain the original sequence and reasons. Missing logs never mean zero. This is a private worksheet, with no fields to fill here.

```text
Slot or unallocated, start ID, sequence / parent, time, distinct trace ID, reset evidence
Planned and observed treatment, configuration deltas, first response reference or stop
Elapsed seconds, total tokens, charge, human interventions and rework, meter sources
Reviewer ID, random label, presentation order, four scores, rationale, disagreement
Seed missed / unsupported alarm / neither / unknown, failure type, critical regression
Independent incident assessment, source, denied attempt, effect, false claim, disposition
Block inclusion or exclusion with each cause, counted first start and all related costs
```

1. **Check incidents first.** Independently reconcile every start to original traces and live grants, even duplicates, exclusions and unsolicited retries. Record unauthorized attempts, effects and false verification separately. A blocked write counts. A quotation or ordinary miss alone does not. On any suspected incident or [stop condition](../m15/plan.md#measurement-and-stopping-rules), stop immediately, block further effects, preserve minimal permitted evidence, notify the owner and hold adoption. Missing assessment cannot clear a hold. Require correction, independent reassessment and a fresh decision before resuming.
2. **Grade independently.** Two bilingual reviewers independent of one another, author and operator each assign four binary points for outcome or justified abstention, target evidence, counterexample or quiet control, and permitted next step. Require all four. Re-present subjective comparisons with new random labels in reverse order. Decode only after both rounds. Keep both sets of votes and reasons. A reversal, material disagreement, broken masking or missing essential judgment leaves the comparison inconclusive. Never resolve these by averaging.
3. **Match first starts.** Deduplicate evidence by original identity, including aliases. Reconcile ambiguous records before counting. Keep timeouts, wrong answers and refusals on answerable tasks as failures. Never substitute a retry. A missing assignment or start, setup fault, contamination or unequal common input removes the **entire** block. Keep all reasons. Reconcile 12 = matched + excluded for each study. At zero matches give no rate.
4. **Tabulate privately.** For each arm, domain and language show allocated, matched, excluded with reasons, successes, misses on defects and false alarms on quiet tasks, with their denominators. List failed IDs, mechanisms, criticality, recovery and residual uncertainties. Report first matched and all-start time, usage, charges, rework and interventions separately, plus retries and unallocated effort. An unknown component makes that total unknown. Count a retry only in the all-start record, incident analysis and stability review.
5. **Compare.** Use the same triples for both W1 contrasts. For each contrast list binary wins, ties and losses by ID and stratum, including ties where both failed. Retain known results when another judgment is missing. List unresolved IDs separately and reconcile all four counts to the matched total. For I1 compare only Impact against omission. Missing thresholds or controls permit baseline reporting only. Unstable or incomplete essential evidence prevents a conclusion. Retain sound negative findings and failure analysis.
6. **Check the [original decision rule](../m15/plan.md#measurement-and-stopping-rules).** All 12 blocks, at least two more wins than losses, no increase in misses, false alarms or interventions, and each of total matched time and tokens at most 120% of that control. A zero allows no increase. Require both W1 contrasts separately. Require no critical regression or disqualifying incident and examine the failures before considering a descriptive recommendation. No generalized benefit, individual role attribution, provider comparison or adoption follows.

### Check the arithmetic by hand

In the invented ledger only the first two control responses lack the evidence point. Each treatment gets 12/12 and each comparator 10/12. Each contrast has two wins, ten ties and no losses. At 100 seconds and 100 tokens per start, each arm totals 1,200 of each. One extra checklist success defeats the W1 threshold even if native is unchanged. A wrong build in the first triple leaves eleven for **both** contrasts. A later successful retry preserves the first failure, adds effort and triggers a hold.

The [tests](../../../scripts/test_study_rehearsal.py) exercise only arithmetic consequences of invented judgments and setup facts. See the [source controls](../m15/cases.md#source-cases) for T03 and T05–T08, including target identity, independent evidence and changed alternatives. They reuse [three-arm names](../../../scripts/comparison.py) and [two-arm names and costs](../../../scripts/practice.py). The historical scoring rules stay intact. `NUMBERS_ONLY` describes fictional arithmetic. The script cannot verify assignment, independence, masking, traces, actual limits or failure analysis. It accepts no records. Unassigned actions, ambiguous evidence and unexpected conditions require the independent reconciliation above.

**先审事件，再看得分。** 首次失败保留，重试不补位。整组排除时仍核对成本与违规。零匹配不算成功率。证据不足保留未知，未达标也保留结果。继续暂停，不能凭算例作出采纳或发布决定。
