---
name: xavier-onboarding
description: "Trace an unfamiliar or weakly reviewed area read-only on a live Xavier request. 用 Xavier 只读梳理入口、调用链、失败路径和测试，判断哪些工作可以继续。Skip unselected work, repairs and unsolicited audits."
---

# What can we trust here?

Respond in the developer's language. Apply the local [working rules](references/working-rules.md). Request a checked copy if they are missing or suspect. Answer in chat. This inspection authorizes no code execution, repair, dependency installation, cleanup or stabilization.

1. **Set the depth.** Identify the decision, target, allowed inputs and time limit. For orientation show a starting point, one important dependency and where to read next. For focused assessment follow one behavior through success and failure, testing the evidence behind a specific decision. Only on a wider audit request expand to adjacent callers, integration boundaries, competing failure paths and coverage gaps. List what remains uninspected.
2. **Trace a real path.** Pin the source and relevant local changes. Cite a path and symbol at every hop from an actual entry through the caller to the behavior, then back to the observable result. Name an invariant, a small counterexample, who sees the failure and the test that would notice. Stop at a missing implementation. Distinguish agreed intent, source facts, observed runs and inference. Never fill in an absent caller.
3. **Challenge confidence.** Match tests and supplied observations to that exact path, target and current version. Compare expected and observed values, error handling and side effects. Would the check still pass with the guard removed or the result reordered? Label an untried variant as a prediction. A familiar developer, a successful environment check or a high coverage number cannot close a missing case.
4. **Recommend one next step for the stated decision.** Proceed where matching evidence supports the narrow task. Proceed with constraints when a gap can be isolated. Recommend prerequisite repair when a demonstrated blocker prevents the check. Report insufficient evidence when the path, rule or result cannot be established. Give the reason, remaining risk, smallest discriminating check and any needed authority. Preserve unrelated failures. Reassess after recovery or version drift.

For example, an order test may support a reader's trace but miss an invalid row that clears prior results. Request the actual error handler and a matching observation before relying on that interaction. A scoped recommendation grants no approval to change the project.
