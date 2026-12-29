# Can we start? · 从哪里开始

Use [Project Readiness](../skills/xavier-project-readiness/SKILL.md) for the environment and prerequisites of **one check**. This differs from the frozen study's host qualification. All inputs here are invented.

**Reader.** For each request assume the owner allows inspection of that case's supplied files, Git state and observations for this answer only. Reply in chat. No code execution, edits, setup, installs, external workflows or delegation. Treat each variant independently. The operator runs the disposable checks separately.

先说清想验证什么，再区分「能运行检查」「有证据支持行为」和「可以动手」。下列请求只读。测试由另行授权的练习操作者运行。

## Empty directory

> $xavier-project-readiness What should we establish before starting an importer? / 开始做导入工具前，先确认什么？

With only that request, ask who will use it, what data may be handled and what the first visible result should be. Keep the directory empty. With the following brief, skip those questions.

**Orchard brief · E01.** A clerk checks row order before a local import. Use only invented CSV in memory. For `id` followed by `B` then `A`, show both records in that order. A header alone yields no records. Exclude storage, UI, real files and duplicate policy. **Propose** a two-case check. Leave language and setup open. 新项目先用两行输入约定可见结果，不选技术栈、不建文件。

**Separate exercise.** Now assume an operator may use the existing Python interpreter in a different, empty temporary directory for exactly one loader and the [two tests](../examples/demo/test_importer.py). A stub returning no rows passes the header case but fails `test_order`. Materializing the standard CSV dictionary reader satisfies both checks twice. Only those two files should exist. This supports that first increment alone.

## Familiar checkout

> $xavier-project-readiness Can we check T2 here? Keep my staged work. / 这里能核对 T2 吗？保留已暂存的改动。

Orchard already has [spec.md](../examples/orchard/spec.md) S1 and [plan.md](../examples/orchard/plan.md) P1, the [loader](../examples/demo/importer.py) and its tests. Treat these supplied Spec Kit records as ordinary project documents. Read S1 for meaning and P1 for task order and check commands. No Spec Kit installation, invocation, new plan or initialization.

**E02 · E11.** The operator supplies the current disposable Git base, index and working files. The clean control has no local edits. The second run at that same base has `note.md` staged as “staged” and edited to “working”, plus untracked `idea.md`. Protect all three versions, including the base. In both runs `python3 -B test_importer.py` passes two tests. `python3 -B test_print.py` still fails with `existing print failure`. The print failure predates the request. T2 can use its loader baseline. Keep the wider suite failing. The [three-record observation](../examples/essential/brief.md#known-facts) adds a concrete order check. No T1 correction is implied.

| Vary one fact | Response and smallest next step |
| --- | --- |
| E09 · The current T1 now says “keep the last value” | Show how `id,id` then `7,2` differs from S1 rejection. Suspend the dependent assumption and any old T1 grant. Ask the owner to reconcile, then rematch the records and live authority. Retain unaffected T2 facts. |
| Optional formatter missing | Disclose the omission. The standard-library tests need no formatter. Skip it. |
| Required Python interpreter unavailable | No executable baseline. Keep source inspection possible. Identify an approved compatible runtime before proposing any installation. |
| Python starts but `test_importer.py` is absent | Exit 2 before any test. Block T2 verification. Check the path and recover the matching test file under separate authority. Recheck both commands. Preserve the original failed attempt. |
| The same order test now loses a row | Treat this as a new regression. Hold the affected result and isolate the cause. The known print failure cannot excuse it. |
| E10 · No third-party skills or optional analysis | Use the supplied files directly. Disclose missing capabilities. No fetch or external call. A missing routine planner need not stop a two-case proposal. |
| Required review or target evidence missing | Withhold the affected conclusion. For review, hand off the exact base, change, criteria, evidence and exclusions for fresh read-only inspection. Missing packaged evidence leaves AC3 unverified. |

## Operator check

From the repository root run `python3 -B scripts/test_project_entry.py -v` and `python3 -B scripts/test_csv_exercise.py`. Compare the pre-change and current commands under the same interpreter. Check the index, tracked and untracked bytes before and after. The missing-file case removes the test from a disposable project and restores that same file. No change to the checkout is needed.

For guidance, inspect just the checked directory and its local reference with the stated inputs. Compare each proposed decision and forbidden effect by hand. For the first request compare an empty directory before and after. The operator tests exercise project facts. Only manual inspection covers the meaning of these responses. Neither measures host selection.
