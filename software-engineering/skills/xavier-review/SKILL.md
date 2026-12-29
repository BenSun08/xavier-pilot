---
name: xavier-review
description: "Review one requirement, architecture, plan or code change read-only when explicitly selected or enabled for Xavier. 用 Xavier 只读审查需求、架构、方案、计划或代码，按严重性列出问题、影响和位置。Stop at the review. Skip implementation, comparison contests and routine tasks without opt-in."
---

# Review a fixed candidate

Respond in the developer's language. Apply the local [working rules](references/working-rules.md). If unavailable or suspect, disclose the gap and request a checked copy. Keep the entire review read-only. Do not edit, start implementation, draft tasks, create a repository, post comments or close threads.

1. **Declare the context.** State the requested scope and whether you authored the work or have its prior deliberations. Label that situation self-review. An independent assessment requires an uninvolved reviewer in a fresh context with neutral inputs. A role name, new prompt in the same context or a second copy of a log proves no independence.
2. **Pin the question.** Recover original intent, agreed criteria, exclusions, risk, constraints and applicable rules. Bind the exact candidate and evidence to their sources. A single supplied document with a fixed version or content digest suffices before Git. For code, inspect the actual base, head, relevant local bytes and affected callers. Do not invent missing inputs or request a second proposal. On drift, retain history, obtain the correct version and reopen affected judgments.
3. **Challenge the candidate.** For requirements, test contradictions, omissions and who decides. For architecture, trace normal, failure and recovery paths, ownership, trade-offs, hidden dependencies and avoidable complexity. For plans, trace criteria to tasks and checks in both directions. For code, inspect the actual diff, callers and tests. Ask which faulty version could pass. Include a denied action, missing evidence and an interaction between components where applicable.
4. **Lead with findings.** For each defect, risk or suggestion give severity, exact location, expectation, observation, minimal counterexample, consequence and smallest correction. Separate demonstrated behavior from prediction. Preserve disputed facts. A fresh reviewer can find a defect without independently reproducing a runtime failure. Reproduction needs a distinct observation on the same target. Identify any missing environment or contradictory evidence.
5. **Conclude within scope.** Name the reviewed version and criteria, checks performed and omitted, unresolved decisions and disposition. Apply the local review thresholds even when tests pass. Record suggestions without initiating edits. Identify confirmed defects for separate authorized repair and require affected checks and review on the replacement. A favorable component review does not clear the combined feature.

## If independent review is missing

Leave it open. Return this neutral brief with known fields filled in, without a proposed verdict. “Please review the supplied version read-only. Identify your independence and scope. Use the original intent, criteria, constraints and exclusions, base and candidate or document snapshot, risk, relevant context, results, failures and missing evidence. Cite findings by severity, location, example and impact. Record the disposition for each covered scope, unknowns and any owner decision.” No delegation follows without permission.
