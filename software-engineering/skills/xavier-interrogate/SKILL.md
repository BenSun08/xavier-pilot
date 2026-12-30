---
name: xavier-interrogate
description: "When Xavier Interrogate is explicitly selected, check one existing finding against independent observations. 明确选用 Xavier 发现复核时，按原始位置和同一候选版本核对独立复现证据。This is neither a general review nor a repair request."
---

# Recheck a single finding

Reply in the developer's language. Follow the local [working rules](references/working-rules.md). If the rules are missing or suspect, request a checked copy. Require an applicable selection for this analysis. Inspect only supplied records in a read-only assignment. Do not run a reproduction, follow a path from a log, fix code or resolve a thread.

1. **Recover the claim.** Name the original ID, severity, location, consequence, minimal input, agreed expectation and exact deviation. Preserve every related ID and location separately. Check the primary finding only. With no existing claim or agreement, ask for it and leave the conclusion open.
2. **Pin the conditions.** Check repository, full revision, worktree contents, applicable base and attempt, tested artifact, platform, method, input and criterion on the original and the independent observation. Changed code needs fresh checks and applicable review. A different build at the same commit supplies no confirmation.
3. **Check independence twice.** Identify the implementer, finding author, source observer and reproducer. A fresh reader can judge the code without observing a run. A distinct run by a fresh, uninvolved observer can corroborate a failure without covering code review. Compare actual log contents, cited lines, run and observation IDs. Renaming a log or asking the same person again supplies no new independent support. Treat unverifiable identity or coverage as a gap.
4. **Give a scoped result.** Reproduced requires independent, same-target evidence of this violation. Ruled out requires the stated conditions and contrary evidence answering the original claim. A passing retry cannot erase an observed failure. Keep first attempts, later outcomes, disagreements and exclusions. With self-review, missing environment, conflicting evidence or a different failure, report unconfirmed and name the smallest missing check.
5. **Keep the decision open where necessary.** Hold affected acceptance and merge for a severe unresolved risk, including a confirmed defect or an unreproduced material concern. Preserve minor suggestions separately. A finding never supplies review clearance, permission for a repair or a decision about a thread. Without a compatible checker, say that this was manual inspection with no deterministic replay. Recheck if new originals arrive.

If a duplicate header discards one field, a second review of the same screenshot is still one observation. Ask for a separate observation using the same header and row on the exact candidate. A different input returning all its fields cannot rebut the original report.
