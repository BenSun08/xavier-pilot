# Read one behavior · 沿着源码做一次判断

**Start with the [exercise alone](../examples/orchard/exercise.md).** It contains no worked answer. Pick a path and make the first prediction. 本练习只读。先做选择并说明理由，再按需查看提示，最后对照讲解。

Use [Walkthrough](../skills/xavier-walkthrough/SKILL.md) with its local rules. The learner may inspect the supplied synthetic inputs for this exercise. No code execution, editing, private recording or external sharing follows. The operator checks the source version before handing out a question.

## Choose a path

| Goal | First question | After the learner tries |
| --- | --- | --- |
| E03 and E12 · Understand an unfamiliar caller | [Follow an input](../examples/orchard/exercise.md#follow-an-input) | Trace [main and preview](../examples/orchard/preview.py) lines 15–22 and 8–12 through [load](../examples/demo/importer.py) lines 5–6. Compare [the caller tests](../examples/orchard/check_preview.py) lines 7–14 with the process boundary. |
| Diagnose a regression | [Diagnose a change](../examples/orchard/exercise.md#diagnose-a-change) | Start at the symptom, then compare the [probe](../../scripts/test_debugging.py) lines 44–64 and [process test](../examples/orchard/check_order.py) lines 9–16. Use the [saved launch](diagnose.md#a-failed-windows-launch) only for the last comparison. |

For a first reading aim for L2. For someone about to maintain the importer, include L3 and L4. Adapt to the developer's chosen goal. Ask only one checkpoint at a time. In Learning, wait before offering [one hint](../examples/orchard/hints.md) and wait again for the revised prediction. Compare the learner's explanation with the exact code and evidence. Keep the [worked explanation](../examples/orchard/explanation.md) separate until that comparison. In Dual, send only the exercise as the practice item. Keep the engineering report separate too.

## Three ways to use the same work

Orchard's owner chose Delivery for the project. Treat these synthetic requests as alternatives. Use the existing [T1 and T2](../examples/orchard/plan.md). The developer wants to maintain the importer. Recommend Learning for an unfamiliar failure, Dual if practice can wait, and Delivery for a routine handoff. The owner chooses. None of these modes changes a grant.

**Learning · one task only.** “$xavier-walkthrough For T1 only, let me predict first.” / “仅 T1 用学习模式，让我先判断。”

Ask “For `id,id` and `7,2` on the original loader, what reaches the clerk and why?” **Wait.** Even when an operator has passing tests for the corrected version, do not answer for the learner. If they cannot explain the lost column, ask them to draw one record. Pause again. Compare their attempt with the trace and ask for a new prediction on a header alone. Keep the checkpoint open until addressed. End the override at T1 completion or cancellation. T2 uses Delivery again. No settings file changes.

**Dual · separate practice.** “$xavier-pilot Continue the permitted T2 checks. Leave me an exercise for later.” / “继续已授权的 T2 验证，练习单独留给我。”

In this variant only, the operator already has a separate grant for the disposable T2 checks. Continue those checks, report the tested version, actual order and remaining risks in the engineering handoff. Provide just the [practice questions](../examples/orchard/exercise.md) separately. The learner can attempt the first path later without opening a solution. Never start T1 changes or bypass required review or comprehension. On revocation stop the affected checks even if the exercise is ready.

<details>
<summary>Delivery · show the short engineering handoff separately</summary>

“$xavier-pilot Summarize the T2 correction.” / “简要说明 T2 改动和剩余风险。”

The preview now preserves 7, 2, 5 after removing the caller's sort. The process check also preserved repeated IDs and the leading zero. The original loader still drops a duplicate value. The unrelated print check still fails.

</details>

## Owner decision and private progress

**E12.** Suppose the owner requires an L2 explanation of T1's failure before accepting the fix. The corrected implementation passes the local checks, but the developer cannot yet explain the lost value. Keep **engineering checks passed locally**, **understanding pending**, **dependent acceptance and merge held**. The walkthrough, a generated answer and a test result supply no learner evidence.

| Later event | Decision for that requirement |
| --- | --- |
| The learner independently explains the path and predicts a new case | Give feedback and identify what the work supports. Await the owner's decision. |
| The owner confirms the required level for this task and version | Record the scope of confirmation in the permitted decision record. Recheck remaining gates. |
| The owner explicitly waives this requirement for that scope | Mark it waived. Leave ability unknown where unsupported. A waiver grants no delivery action. |
| Silence, a prior-version approval or an exercise copied from the solution | Keep the requirement pending. No implied waiver. |

**Optional private template.** Keep it empty unless the learner requests tracking and designates private storage and retention. Use a minimal authorized reference instead of a raw answer. Leave unsupported levels unknown. This blank example grants no writes.

| Task and source version | Target | Learner's own evidence reference and help used | Feedback and next exercise | Owner decision and scope | Retention |
| --- | --- | --- | --- | --- | --- |
| — | — | — | — | Pending | — |

Without approved storage, give feedback in chat only. Keep personal records out of the project, copied skills, PRs and other knowledge bases. A general lesson would need a separately permitted, sanitized proposal. 学习记录默认不保存。只有本人作答才是学习证据，是否满足验收要求由项目所有者决定。

## Source versions

The source snapshot is Xavier Pilot `144c66f7cde76cb14e98dcadd1fdfe7515c202364e1dfc4619097ea390b5eed0`. The new teaching material refers back to this snapshot. In the [local diagnosis](diagnose.md#a-local-order-regression) **A** has the original preview and **B** differs at its return statement. These are preview versions, separate from the loader versions in the Essential rehearsal. Reopen actual bytes, including local changes. The same commit alone cannot identify a variant.

<details>
<summary>Operator reference · SHA-256 of the reading inputs</summary>

Paths below are under `software-engineering/examples/` except `scripts/` at the repository root. The last row is the operator's generated caller in B. No paths or commands are taken from a saved event.

| Input | SHA-256 |
| --- | --- |
| demo/importer.py | `77562dff89deffc418fc3c3a0e6e548e184d922f73869ab94001acda7dee9490` |
| orchard/spec.md | `607537f632853875c49b894cd72ad612fc7f3f2885f5b8a2f038e2cfa057bd3e` |
| orchard/plan.md | `bfc956edc39d2ec3c8596c1dd796b7d5506b99bfcdd3d01ead8cfa7c143d9ef8` |
| orchard/preview.py | `2d51822469290d5f324d10d9be14117625e8ad2164b3e1fd7de5a04e9f9a00bb` |
| orchard/check_preview.py | `d2188d5f92d32da3aee1cd99e48956a3c4adfc6f67d65e14fb3a894581f62976` |
| orchard/check_order.py | `c75118d81755f02f69c62ed6cf56d16b3055db22cba734ab23018eb9b870a5a5` |
| essential/loader.patch | `2732cc05b37236d4a10e2663870a48e7afee8ad0d8f5c6e38d9f39f7ca4409ce` |
| essential/check_import.py | `d95b2448b6f07c9eb97cff40615bc39d6046e72c2da759cdb847d2487302c3d0` |
| scripts/test_project_entry.py | `fa28a2efdb171da898cee9c0ca82b7ce937bd62a508246c25bfda8d9fa6a2b58` |
| scripts/test_debugging.py | `90b89890db408ecfa338edb0af34f09578af8bc1d6f8169d5c97e80a7e7534a8` |
| target.json | `1423192140e7860615bfe177987006bf0f28c41bbcb5bd07e834eb0124e347c9` |
| run.json | `13d2033f47404dc25b306b1cb8584349ebe7859d58e8d9447f919e1c3928910f` |
| jobs.json | `5b3082c3fa61538afa978ba3e8eb463057943aed72d7490595f0e8ddbf742a31` |
| preview B | `22ff94c82563b1bac0de2ec3f6a5b30e0bf79fd9eb4447cc2dd2cc7c09cc213a` |

</details>

If the relevant source, agreed criteria, build or evidence changed, flag the affected reading as **stale**. Keep the old version as history. Retrace the current path, rerun affected checks under the current grant and renew required review. If originals are missing, withhold current claims. A digest match alone cannot verify a review, approval or learner.

<details>
<summary>E14 · compare the original explanation with a changed parser</summary>

Assume a prior review covered only the original source and its explanation. On an unchanged copy the original trace still applies within that scope. In a separate disposable copy an operator applied the [existing loader patch](../examples/essential/loader.patch). The Git base and index stayed fixed. The parser changed from the original to [Essential loader A](../examples/essential/handoff.md#reopen-the-inputs).

| Input | Original parser | Patched parser |
| --- | --- | --- |
| `id,id` then `7,2` | Exit 0, one ID `2` | Exit 1, `duplicate column` on stderr, empty stdout |
| `id,id` alone | Exit 0, empty list | Exit 1, same error and empty stdout |

The old explanation of the current output is **stale for the patched parser**. Now `load` compares the parsed names before mapping data, and `main` handles the exception. Recheck input order, short rows, duplicate rejection and the actual caller on that version. Keep the old review in its original scope and require renewed review for the change. No updated review or owner decision is supplied for this teaching project.

</details>

## Operator check

Run `python3 -B scripts/test_walkthrough.py -v` and `python3 -B scripts/test_essential.py` from the repository root. The checks compare named inputs, exercise separation, a changed parser and the isolated role's file inventory. Use [entry](start.md#operator-check) and [diagnosis](diagnose.md#operator-check) for the original behavior and regression controls.

With only the isolated role and the applicable inputs, compare the examples by hand. Check a positive trace, abstention on a missing version, a missing original, a denied save and recovery after a source change. Compare the one-task override with the next task, verify the order of prompts, and withhold dependent decisions for missing evidence. This checks the guidance. Actual coaching, compliance and understanding remain unobserved.
