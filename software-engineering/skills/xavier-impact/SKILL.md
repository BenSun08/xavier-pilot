---
name: xavier-impact
description: "Trace one hidden dependency when Xavier Impact is explicitly selected for the task. 仅在明确选用 Xavier 影响分析时，追踪一个可能受影响的调用方、反例和最小验证。Ordinary caller checks require no optional analysis."
---

# Trace one change to a consumer

Respond in the developer's language. Read the local [working rules](references/working-rules.md) first. Stop if the rules are missing or suspect. Check selection, access and expiry independently. Keep a read-only request in chat. An analysis selects no other procedure and authorizes no action.

1. **Pin the question.** Name the proposed change, decision, consumer and source locations. Identify the exact code, dirty contents, platform, artifact and relevant attempt or the supplied specification and design contents. Never invent a commit. If the change or consumer cannot be identified, say which evidence would permit a trace.
2. **Follow one dependency.** Walk from the change through a concrete caller, configuration or packaging step to an observable invariant. Separate supported facts from assumptions. Give the smallest input that could break the invariant, one control where it should hold and the cheapest discriminating check. If no path is affected, explain the inspected boundary and the change that would reopen it.
3. **Match evidence by hand.** Compare the agreed criterion, expected and observed results, method, environment, actual build, source, observation ID and locator. Keep gaps for missing proof and block mismatched evidence. Retain failures and contradictory attempts. A match clears only its own gap. Designs support no execution claim.
4. **Report uncertainty.** Attribute a proposed cause or no-impact judgment to its author with rationale, contrary evidence and limits. Report the path, counterexample, check, current gaps and next permitted inspection. Leave verification, review and acceptance separate. If no compatible checker and original inputs are available, say “Manual inspection only. No deterministic replay.” Never fetch a tool.

For example, a runtime import may escape a static bundler. Launching the packaged window could then fail before it opens even if a source test passes. Compare the exact package inventory and runtime search path. A missing launch record alone establishes neither cause. A second build at the same commit cannot close the gap. Reassess when evidence for the first build arrives.
