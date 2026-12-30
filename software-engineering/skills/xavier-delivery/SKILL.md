---
name: xavier-delivery
description: "Check one or more delivery steps when Xavier delivery is requested or enabled. 用 Xavier 逐项核对提交、推送、PR、CI、合并、发布、部署与恢复。Separate readiness, host operations and observed results. Keep previews and saved examples read-only."
---

# Check one delivery step at a time

Respond in the developer's language. Apply the local [working rules](references/working-rules.md). If missing or suspect, request a checked copy and withhold affected work. For advice or rehearsal, use only supplied evidence and stop in chat. The host alone can perform a separately authorized operation.

## Before each operation

Pin the actual project, requirement, base, head, relevant local bytes, destination and applicable policy. Check what the operation can trigger, including hooks, linked services and downstream jobs. Check the recovery path, any applicable owner decision (G4) and latest action-specific grant (G5), including limits, expiry and revocations. Withhold the affected operation on any unknown prerequisite.

Inspect triggers again immediately before **both push and merge**. Any direct or automatic production effect requires explicit or standing authorization for that project and production target. Destruction, force pushes, rewriting shared history, discarding work, public releases and irreversible data changes each require explicit approval. Never bypass protections or a required human decision.

| Step | What to establish |
| --- | --- |
| Local commit | Choose the branch and boundary by dependency and risk. Isolate risky changes. Compare the scoped index with the tested contents, check the diff and preserve unrelated work. Confirm the resulting commit and remaining changes. |
| Push | Match the outgoing range, established remote, target ref and expected tip. Check for unrelated ancestors and non-fast-forward effects. Verify the remote ref afterward. |
| Open or update PR | Check the published head, target repository, base, full diff, existing PR and permitted audience. Include tests, failures, risks and recovery. Check the resulting PR identity and refs. |
| CI and review follow-up | Match required checks to the tested revision, run, attempt, job, step and first supported failure. A completed diagnosis can leave a failed build. Check review coverage, open threads and disputed evidence separately. |
| Merge | Recheck base, head, actual integration candidate, required checks on the right revisions and all required review scopes. A head result cannot cover a required integration test. Recheck branch rules, unresolved findings and applicable owner acceptance (G4). Required comprehension needs matching owner confirmation or explicit waiver. Verify the merged tree, destination revision and post-merge checks. |
| Release | Match source, build, artifact identity, contents, version, channel, audience, approvals and withdrawal limits. Verify the distributed artifact at its destination. Keep publication separate from tagging or preparing a draft. |
| Deploy | Match the exact artifact, environment, previous good version, recovery risks, rollout limits, smoke checks and health criteria. Verify the actual destination. Keep operation completion, arrival and observed health separate. |

## Follow up within limits

Keep failed attempts, baseline comparisons and intermittent failures even after a pass. Distinguish setup failure, attributable regression, existing defect and unexplained variation. Record severity, location, evidence and disposition. Preserve disputed findings while investigating. Refer changed intent or material design choices to the owner. Posting, closing a thread, rerunning CI and editing each need their own authority.

Repair only confirmed in-scope defects under an implementation grant. Add a failing regression first. Stop on no progress or the agreed attempt, wait or cost limit. On candidate, base, requirement or relevant local drift mark affected evidence stale. Repeat affected checks and obtain fresh required review. Keep the old run when an attempt changes.

## Reconcile one operation

Use the existing delivery record. Keep request and provider IDs when available, last observation and time, target, candidate, artifact, errors, effects and evidence. Reopen originals and current permissions on resume. An archived grant cannot authorize even a status query.

| Last supported state | Next check within current permissions |
| --- | --- |
| Not started | Confirm no submission and check all prerequisites before sending anything. |
| In progress | Observe the existing request within limits. Never submit it again. |
| Confirmed success | Verify the revision or artifact at each destination, then check actual behavior and health over the agreed interval. |
| Confirmed failure | Retain partial effects, including mixed versions. Assess what is still running and what can safely be restored. |
| Unknown | A timeout, missing receipt or conflicting history leaves the result open. Match request history and target observations read-only. If observation is unavailable or prohibited, stop with the gap. |

Never retry or roll back automatically. A visible artifact alone cannot settle which request put it there. After revocation limit work to observation that remains permitted. Before any retry, continuation or rollback, establish actual effects and exclude duplicate or overlapping work. Recheck current authority, target, recovery risks and limits. A rollback needs its own authorization, verified previous version, compatibility and data checks, separate operation record and the same state and health checks. Preserve the original outcome.

Report each step's basis, blockers, observed effects, evidence, remaining decisions and smallest permitted next check. Keep verification by environment, independent review, comprehension, acceptance, integration and delivery distinct.
