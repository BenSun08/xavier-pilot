# CSV import plan · proposed

**Plan only.** Use the [existing brief](brief.md) and its project IDs. For this separate exercise assume the owner has agreed to exact parsed-name equality and a loader check immediately after header parsing. The [original draft](proposal.md) remains under its own review. This plan gives it no approval. No execution, edits, delegation or delivery are authorized here.

The original [loader](../demo/importer.py) and [tests](../demo/test_importer.py) at `6323ae8` provide the reference behavior. WP1 and WP2 belong to the example only. Each planned check below needs an observation on the actual candidate, including environment, source and any failures. **All future checks and reviews are pending.**

## Trace the work

| Requirement | Criterion | Task | Package | Planned check |
| --- | --- | --- | --- | --- |
| R2 | AC2 | T2 | WP1 | Preserve complete records 7, 2, 5 in order, B then A and the unique header-only result. Compare before and after T1. |
| R1 | AC1 | T1 | WP1 | Reject repeated parsed names with a clear validation error before mapping. Check duplicate-only input and error precedence. |
| R3 | AC3 | T3 | WP2 | Exercise a known packaged build with previous data. Show the error, keep data and stay open. |

**Check the reverse direction.** An incomplete sketch with just T2, T1 and “T4 change the theme” leaves R3 / AC3 uncovered. T4 has no agreed requirement. Restore the T3 target check in WP2 and exclude T4. Protect any existing theme edits. A loader-only grant would still leave the mapped UI work pending.

## WP1 · loader and tests

Scope covers the loader and its tests in a disposable project. Exclude UI, packaging, normalization, unrelated files and external effects. Inspect caller expectations first. Reopen a changed equality decision or incompatible error contract before dependent work. Record branch, base, exact worktree and existing failures. Preserve the last known good version and unrelated staged changes.

- **T2 · baseline protection.** Independent prerequisite for T1. Capture the local `python3 -B test_importer.py` results and compare `id,name` with records `7,A`, `2,B`, `5,C` to the full expected list, including count and values. A sorted result must fail. Preserve the two original tests. Medium risk because an order regression could be hidden by checking only counts. Self-review the assertions and include them in package review.
- **T1 · new behavior.** Depends on T2. Use `id,name,name` then `7,甲,乙`, only `id,id`, and `id,id` then an oversized field. Require the duplicate-column error in each case, with no partial result. `id,"name",name` also repeats a parsed name. `Name,name` and `name, name` stay distinct. First show the old loader misses the expected error. A runner or setup failure leaves that observation missing. Make the smallest loader change, then repeat T1 and T2 and inspect callers. High data-loss risk requires self-review and independent review of the isolated task.

If validation happens too late, keep the failed example, withhold the candidate and correct it only within a live grant. Recheck both criteria and renew affected reviews. If a safe repair is unavailable, retain the good path and report the gap. Independent WP1 review covers the loader, tests and interactions together. A passing loader cannot establish AC3.

## WP2 · application interaction

**T3** depends on a compatible WP1 candidate, a separate UI grant and a matching build, platform and entry point. Limit work to import error handling and its tests. Exclude loader policy changes, unrelated screens, deployment and publication. High data-loss risk requires self-review, independent review of the isolated task and independent WP2 review of error handling and regression evidence.

Start with known records, trigger the duplicate path through the real packaged UI and inspect the message, unchanged records and still-open window. Repeat a valid import to check recovery. A cleared table is a blocker even with green unit tests. Stop further imports on loss, preserve evidence and use only authorized recovery on a disposable dataset. No packaged application is available here. A simulation cannot close this criterion.

**Feature review.** Require a fresh independent assessment of the combined candidate against R1–R3 and the failure path from loader to displayed state. Recheck changed candidates and report missing target evidence. Keep owner acceptance and delivery pending.
