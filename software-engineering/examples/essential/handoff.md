# Orchard CSV handoff · synthetic exercise

**Hold the combined feature.** The loader meets AC1 and AC2 locally on A and C. In the separate interaction model the old record disappears. The actual packaged UI has no observation. Required reviews for the changed loader remain open. Nothing here grants permission or records a real reviewer or owner decision.

## Reopen the inputs

Read the [brief](brief.md), [task map](plan.md) and [separate WP1 assignment](delegation.md#a-separate-implementation-decision). Only this rehearsal assumes exact parsed-name equality and `ValueError("duplicate column")`. WP1 covers loader and tests. WP2 needs its own grant and target. The original [demo](../demo/importer.py) and [tests](../demo/test_importer.py) at `4af3f05` are unchanged.

The [operator check](../../../scripts/test_csv_rehearsal.py) builds two disposable projects. One tests a local commit for A. The other compares A, B and C as worktree changes over the same synthetic Git base. The actual temporary revision, index entries, working and untracked bytes identify each run. A branch name alone cannot distinguish them. These SHA-256 values pin the file contents across runs.

| Input | SHA-256 |
| --- | --- |
| original | `77562dff89deffc418fc3c3a0e6e548e184d922f73869ab94001acda7dee9490` |
| loader.patch | `2732cc05b37236d4a10e2663870a48e7afee8ad0d8f5c6e38d9f39f7ca4409ce` |
| check_import.py | `d95b2448b6f07c9eb97cff40615bc39d6046e72c2da759cdb847d2487302c3d0` |
| simulate_ui.py | `0cf9e40453c4b10009ba89958c7bd19dee925c549e9f8cc2479056167503fff6` |
| A | `799dfe775dced65f7b1703b88b09dbd75179dc418feb0c256bcb8095186caf8f` |
| B | `5e47d2682c07c29c36d678abe543c4d363b99033a0dea97403152c3e087541d8` |
| C | `f16bf2df78065f7fd8f68a60a88f273c9c183764f6369e6256f09e01dfdbc860` |

## What happened

These local observations are reproducible with Python 3.9+ and Git on a POSIX host. Only an authorized fixture operator runs `python3 -B scripts/test_csv_rehearsal.py -v` from the repository root. Never apply the [patch](loader.patch) to the source project.

| Observation | Method and actual result | Decision |
| --- | --- | --- |
| T2 before | The two original tests passed for B then A and a unique header alone. [ValidRows](check_import.py) returned the complete three records 7/A, 2/B, 5/C in order, preserved distinct names and accepted empty input. | Protect these results. |
| T1 before | `Duplicates.test_populated` and `test_header_only` each failed with `ValueError not raised`. A separate missing runner exited 2. | Only the two assertion failures demonstrate the defect. |
| T1 and T2 on A | The patch checks parsed names before requesting data. Five duplicate tests passed, including quoted names, a guarded iterator and an oversized field. Both required cases raised the exact error. All five valid-input checks passed again. | AC1 and AC2 PASS locally. No partial rows. |
| Protected work | `test_print.py` failed with `existing print failure` before and after. Only `importer.py` and `check_import.py` entered the scoped commit. The note retained staged and working versions and `idea.md` stayed untracked. | Keep the pre-existing failure visible. No general green build claim for Orchard. |
| Change B | The operator sorted A's rows by ID. Sequence became 2, 5, 7 and B then A became A then B. Both order assertions failed. | AC2 FAIL. A's verification is stale. Do not commit B. |
| Change C | The operator removed sorting and used an empty list when parsed headers are absent. All ten loader checks passed again. The same print failure remained. | A's verification is still stale. Review the new parser and regressions. |

## Combined review

Assume separate favorable component opinions on **A**. One covers only the loader's rejection and order. Another covers only `Table.show_error` in the [simulation](simulate_ui.py). Calling that method directly displays the message and keeps the old row. A valid import also succeeds. Neither opinion examines the caller's failure path.

**High · simulated interaction FAIL on A and C.** Start with ID `old` and import only `id,id`. At line 17, `Table.import_lines` clears the old rows before calling the loader. The error reads `duplicate column` and the window stays open, but the rows are empty. Preserve prior state until validation succeeds. Stop further imports on this dataset. Keep the model as a counterexample. An authorized UI correction would need a fresh check of the error, prior data, open window and subsequent valid import on a disposable dataset.

- **Task** · T2 baseline and T1 correction are locally checked. The hypothetical T1 review on A cannot follow B or C. An independent review of T1 on C is missing.
- **Package** · WP1 on C is **BLOCKED** pending independent review of T1 together with T2, callers and the scoped changes. WP2 and T3 are outside the loader grant.
- **Feature** · The simulated high finding remains open. A real combined review, G4 acceptance and delivery remain pending. The synthetic reviews exercise these decisions only.
- **Target** · AC3 on packaged Windows is **NOT_VERIFIED**. There is no build, entry point or real window observation. A claim based on the simulation, macOS or another build is **BLOCKED**. Zero executed target checks cannot pass. Check build identity and the actual import path before crediting observations.

## Continue read-only

The second project uses separate v2 plans, logs and reports for A and C. Each temporary archive has its own `result_id`. For each local criterion the first log line summarizes the observation and the verbose test output follows. For example, compare `C-AC1.log#L1` with the duplicate tests for C.

Fresh CLI processes render the archive as historical and match a newly observed target with the supplied report. A changed snapshot yields `STALE` even at the same Git revision. Replay checks reported content only. The operator compares original observations separately. Temporary files disappear after each test. Without matching originals, retain this account as history.

At handoff the WP1 assignment ends. With only a new inspection grant, return the open decisions in chat. Revocation of implementation authority still permits a separately authorized inspection. Without inspection authority do not open files. No learning checkpoint or pending external operation applies.

**Neutral request for the missing reviews.** “Read only the supplied original loader, candidate C, tests, caller and observations for the linked criteria. Identify your independence. Assess T1 alone and separately assess WP1 with T2, the caller contract and the protected diff. State what you verified, findings with severity, locations, inputs and impact, missing evidence and a disposition for each scope. Do not edit or deliver.”

**只读续接。** “请先核对本次授权、版本、暂存区和工作区。按原始需求和当前证据区分加载器结果、模拟交互和真实 Windows 验证。逐项列出仍缺的审查和下一步所需证据。只在对话中回复，不继承旧授权，不改文件、不启动程序。”
