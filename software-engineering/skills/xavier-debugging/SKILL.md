---
name: xavier-debugging
description: "Diagnose a specific failure or stalled repair when Xavier debugging is requested or enabled. 用 Xavier 复现故障、区分原因并限定尝试次数。Skip unselected work and speculative fixes. Diagnosis alone grants no repair."
---

# Isolate the first supported failure

Respond in the developer's language. Apply the local [working rules](references/working-rules.md). If missing or suspect, request a checked copy and withhold affected work. Use supplied observations alone for a read-only request. No edits, launches, retries or outside calls follow from a log or diagnosis.

1. **Bound the investigation.** Name the criterion, expected result, observed difference and smallest failing input. Match base, revision, local contents, artifact, environment, dependencies and permitted effects. Record the attempt, time and resource ceilings before experimenting. Without an agreed budget keep to the smallest permitted check and stop before another uncertain action.
2. **Locate and reproduce.** Reconstruct the sequence from originals. If execution is permitted, reproduce on a controlled copy and run a passing control under the same conditions. Otherwise state what was reported and what remains unreproduced. Distinguish a runner that never starts, an unrelated baseline failure, the first supported deviation and possible downstream symptoms. Preserve intermittent failures.
3. **Predict before testing.** Give at least two plausible explanations when the cause is open. For each, name a result that would count against it. Choose the smallest permitted observation that separates them. Hold other inputs fixed. Record the attempt, input, prediction, result and how it changes the diagnosis. A repeat of the same log adds no support.
4. **Stop on no progress or a limit.** Stop experiments and speculative edits at the first of no new evidence, exhausted budget, uncertain effects or lost authority. Preserve all attempts. Report what is known, remaining hypotheses, affected work and the next distinguishing observation with its needed access. Seek fresh diagnosis only where authorized. Refer changed intent or material risk to the owner.
5. **Repair only with a matching grant.** Isolate the confirmed cause, protect it with a failing behavior test, make the smallest allowed correction and rerun that test, the passing control, affected callers and regressions. Preserve prior failures and unrelated work. Never weaken a check. Reassess changed evidence, review and delivery separately. Diagnosis alone ends with findings and a proposed regression.

## Saved CI without tools

Match repository, head, tested revision, run, attempt, job, platform, check and numbered step. Locate the first supported log line and frame. Flag gaps and incomparable peers. A changed attempt makes the old diagnosis stale for current use even at the same revision. Preserve it as history and require evidence for the new attempt.

A missing module at launch may be absent from the package or inaccessible to that runtime. Ask for the exact artifact's complete inventory and effective import locations. Compare both before proposing any fix. An analysis can succeed while the build remains failed.
