---
name: xavier-implementation
description: "Implement a bounded, authorized Xavier task or work package, protect existing work and return verification and review evidence. 用 Xavier 在授权范围内实施、回归、自审并交接。Skip reviews, previews, plan-only requests, unselected work and missing grants."
---

# Implement the agreed behavior

Work in the developer's language. Apply the local [working rules](references/working-rules.md). If the rules are missing or suspect, request a checked copy and withhold affected work. A plan or skill selection alone cannot start implementation.

1. **Establish the boundary.** Match the live owner grant to the project, version, task IDs, allowed operations and paths, exclusions, review needs, costs, limits and stops. Confirm current intent and significant design, including affected callers. Preserve the base, staged, unstaged and untracked work. Record relevant files and existing failures before editing. If the baseline cannot support a claim, narrow it.
2. **Choose an eligible task.** Respect dependencies and exclusions. Within an authorized set proceed without routine confirmation. Recheck changed scope, expiry, revocation and required checkpoints. Block only dependent work when a prerequisite, mandatory review or decision is missing. Never broaden the grant or silently change success criteria.
3. **Demonstrate the difference.** Protect existing behavior first. For testable changes, establish the expected outcome independently, observe the intended failure, make the smallest correction and repeat the check and regressions. Include boundary, negative and denied cases. Separate runner failure from a failed assertion. Preserve the first attempt. Explain alternative evidence for non-executable work and obtain agreement before a high-risk exception.
4. **Investigate failures.** Reproduce, compare with the baseline and try a check that separates plausible causes. Fix confirmed in-scope defects within authority. Preserve unrelated failures, disputed risks and suggestions separately. Stop speculative changes if evidence stops improving or limits are reached. Report attempts and the next distinguishing observation. Escalate changed intent and consequential decisions.
5. **Review and commit narrowly.** Inspect actual behavior, callers, test sensitivity, regressions, exclusions and the complete diff. After successful targeted checks, commit only if authorized. Inspect the exact staged changes. Isolate the intended paths and hunks without moving or including unrelated work. If isolation is uncertain, leave the commit pending. Verify the resulting commit and remaining worktree. A local commit grants no remote action.
6. **Close only supported scopes.** Apply the local review requirements to the isolated task, package interactions and combined feature. Bind each decision to its actual inputs. Recheck affected behavior and renew review after changes. Report what passed locally, failed or remains unverified on target, open findings and review coverage, pending acceptance, delivery and next permitted step. A favorable component verdict cannot clear a combined failure.

## Working alone

For an authorized loader-only task, compare valid rows before and after the smallest change. Reproduce the bad input with a functioning runner. Leave the UI untouched. If the error contract changes, stop affected work and return it to the owner. If independent review is missing, supply a neutral read-only request with base, candidate, criteria, callers, changes and evidence. Do not claim package or feature completion.
