# Ledger retrospective · synthetic

## Routine note

The [D27 test rollout](../delivery/route.md#two-checkpoints) reached both nodes. The editor received record 7 and the viewer received nothing at both observation times. Retain the unrelated P4 print failure and the spent CI retry. No release-process change follows from this success.

## Incident review

**What remained broken?** The [alternative D28 exercise](../delivery/incident.md) ended with both nodes serving the previous version. That restored the old access policy. Editors still could not export record 7. The two routes are separate simulations. D27 is no baseline for an improvement claim.

| Observation | Consequence | Limit |
| --- | --- | --- |
| At minute 1 the [request](../delivery/rollout.json) timed out. At minute 2 the [first observation](../delivery/revoked.json) supplied no provider history. | The operation remained unknown. One permitted read remained through minute 6. | The timeout could have occurred before or after the host accepted the request. No replay or rollback was authorized. |
| At minute 4 the [second observation](../delivery/partial.json) confirmed failure. East served the new build, returned an editor error and denied the viewer. West still served the old build. | Stop. The read allowance is spent. Preserve both observations as parts of **one** failed operation. | West's editor denial is expected on its old build. It cannot corroborate the East failure. |
| From minute 7 a separate inspection and recovery decision led to [R28](../delivery/rollback.json). [Two later observations](../delivery/restored.json) recorded both nodes back on the old version. | The owner intervened to authorize recovery. The operator verified compatibility and restored service under the previous policy. | The interval ends at minute 14. Elapsed time does not measure hands-on effort. Operator time, token usage and cost are unknown. |

### Project follow-up

Reopen L1 for the project. Under a separate project grant, reproduce the East error on the same build and input in isolation. Check the editor response for record 7, the viewer denial and restoration of the old policy. Compare the service response with the caller's rendering. Preserve P4 separately. Send a confirmed defect and its failing regression to project Implementation. Recheck the replacement artifact and actual destination before asking for acceptance. Nothing in this exercise grants repair or another deployment.

### Unresolved explanation

Both a broken export handler and a stale permission map could explain the editor error. A trace showing the correct permission and a handler exception would weaken the second explanation. A refusal before the handler on an outdated map would weaken the first. Neither trace is supplied. The timeout, split rollout and application failure need separate explanations.

### Possible reusable change

The [first observation](../delivery/revoked.json) records the remaining count. The [timeline](../delivery/incident.md#what-happened) supplies the expiry. A reader needs both. A single line showing them together might help a fresh reader stop on time. The records establish no extra read, no measured benefit and no independent incident assessment. Keep the idea separate from the project follow-up.
