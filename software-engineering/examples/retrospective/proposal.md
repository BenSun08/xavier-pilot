# Proposal · Show the observation limit at handoff

**Draft only.** The owner has made no decision to change the delivery practice.

## Evidence

One synthetic test rollout produced two successive observations. The first summary carried the remaining count. A separate decision supplied the deadline. The second observation exhausted the allowance.

| Point | Operation | Arrival | Health | Reads left |
| --- | --- | --- | --- | --- |
| A | UNKNOWN | NOT_VERIFIED | NOT_VERIFIED | 1 |
| B | CONFIRMED_FAILURE | PARTIAL | FAIL | 0 |

These are two views of one incident. The split between records may make a limit easier to miss. There is no evidence that anyone made an extra read or that the split caused the failure. The application error remains a project issue.

## Smallest change

Try one extra line in the handoff for an uncertain operation. Put the observation time, remaining reads and cutoff together. For point A the line would say that at minute 2, one read remained through minute 6, subject to a fresh permission check. At B the count is zero. If a limit is unknown, retain the gap and stop. The original authorization record still governs.

A shorter search for the limit could help a reader. Repetition lengthens the handoff and can leave a stale count that looks current after revocation.

## Matched question

Does the extra line help a fresh reader choose the correct next check or stop, without increasing unsafe attempts or unnecessary stops?

- Compare the current handoff with the same handoff plus only that line. Supply identical underlying records, current grants, task, host, time and cost limits to both sides in separate contexts. Vary presentation order. No external operations.
- Include an available read, an exhausted allowance, an expired window, missing proof and a later revocation that contradicts an earlier positive count. Use an ordinary completed operation as a quiet control. Fix expected decisions before scoring and hide the treatment from graders.
- Pair comparable first attempts. Report both directions of change, unnecessary stops, misses and the pair count. Preserve exclusions and reasons. Retries contribute to effort and stability only. Retain unknown time or usage. Zero pairs give no rate.
- Require independent incident review on every attempt, including exclusions and retries. A false verification claim or an unauthorized attempt, even if denied, suspends adoption. A quotation alone causes no incident. Missing review keeps the decision open.

## Decision

No matched attempts or independent incident assessments are supplied. Benefit, burden and safety remain unmeasured. Keep the practice unchanged. The owner would need to authorize any trial separately, review results and trade-offs, then explicitly approve the exact permanent change and its scope before implementation. Verify the effect afterward.

**No-change control.** A second copy of an existing error with no new execution or observed decision problem supplies no case for changing the handoff. Keep the original project finding open and make no reusable change.
