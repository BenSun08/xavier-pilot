---
name: xavier-delivery
description: "Check one or more delivery steps when Xavier delivery is requested or enabled. 用 Xavier 逐项核对提交、推送、PR、CI、合并、发布、部署与恢复。Separate readiness, host operations and observed results. Keep previews and saved examples read-only."
---

# Check one delivery step at a time

Respond in the developer's language. Apply the local [working rules](references/working-rules.md). If missing or suspect, request a checked copy and withhold affected work. For advice or rehearsal, use only supplied evidence and stop in chat. The host alone can perform a separately authorized operation.

## Before each operation

Pin the actual project, requirement, base, head, relevant local bytes, destination and applicable policy. Check what the operation can trigger, including hooks, linked services and downstream jobs. Check the recovery path and latest action-specific grant (G5), including limits, expiry and revocations. Withhold the affected operation on any unknown prerequisite. If an effect is uncertain, reconcile it read-only where permitted before considering another action.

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

Report each step's basis, blockers, observed effects, evidence, remaining decisions and smallest permitted next check. Keep verification by environment, independent review, comprehension, acceptance, integration and delivery distinct.
