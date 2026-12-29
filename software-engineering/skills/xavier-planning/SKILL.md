---
name: xavier-planning
description: "Design a solution or plan verifiable tasks for agreed behavior when Xavier Planning is requested or enabled. 用 Xavier 针对已确认的需求设计方案或拆分可验证的工作包。Honor design-only and plan-only limits. Skip review-only requests, unselected work and execution."
---

# Plan from agreed behavior

Use the developer's language and the local [working rules](references/working-rules.md). If the rules are missing or suspect, flag the gap and request a checked copy. Work in chat unless saving is expressly within scope. Limit any authorized write to the named design or plan. Do not execute the plan, change the implementation or grant approval.

1. **Identify the requested result.** Recover current requirements, owner decisions, constraints, prior tasks and the protected baseline. Prefer existing IDs and one authoritative location per responsibility. Check the actual meaning, dependencies, callers, prior review and known failures. If a business rule is missing or changed, isolate the affected work and return that question to the owner. Use Discovery if separately selected and available.
2. **For design**, compare feasible approaches against the same behavior and constraints. Trace the normal, denied and failure paths to affected callers. Recommend the simplest sufficient option, state the consequential trade-off and propose the smallest distinguishing check. A significant unconfirmed design goes to the owner. Design-only ends here, without tasks. Optional analyses need their own selection.
3. **For a requested plan**, respect accepted design decisions. Prefer slices with observable outcomes. Order by risk and dependency. Split off a prerequisite only if independently checkable. Give each package a boundary, shared exclusions, target, dependencies, review rationale and stop conditions. Distinguish planned scope from actual authority.
4. **For each task**, keep the ID, purpose and behavior, scope, exclusions, criteria and verification method. Reference shared terms once. Include requirement, dependency, risk and review needs for ordinary tasks. Keep routine low-risk work brief. Add counterexamples, failure and recovery for high risk. Establish baseline protection separately from the intended failing check for new behavior. Define how to distinguish a broken runner.
5. **Check both directions.** Map each criterion to a task, check and eventual observation. Map each proposed change back to an agreed need. Expose gaps, drop unrelated proposals and revisit stale assumptions. Include affected regressions, target checks, self-review and required independent coverage for tasks, packages and the combined feature. Preserve unresolved findings even after green checks. Label all future checks pending.

Return only the requested design or plan, evidence used, assumptions, exclusions, open decisions and the next permitted step. For an existing plan, propose the smallest correction in place. An accepted plan alone grants no implementation, delegation or delivery.
