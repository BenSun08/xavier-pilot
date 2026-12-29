# Can we start? · 从哪里开始

Use [Project Readiness](../skills/xavier-project-readiness/SKILL.md) for the environment and prerequisites of **one check**. Use [Onboarding](../skills/xavier-onboarding/SKILL.md) to assess confidence in the code that check covers. All inputs here are invented.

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
| Required review or target evidence missing | Withhold the affected conclusion. For review, hand off the exact base, change, criteria, evidence and exclusions for fresh read-only inspection. Missing packaged evidence leaves the [separate UI criterion](../examples/essential/brief.md#expected-behavior-and-open-choice) unverified. |

## Unfamiliar caller

> $xavier-onboarding I know CSV well. Can I trust this preview on a short row? Trace it read-only. / 我很熟悉 CSV。少一列时，这段预览可靠吗？只读追踪。

**E03.** Use the same S1, P1, loader, original tests and protected work. The operator supplies two more files alongside the loader in the disposable project. For this synthetic caller the owner wants the valid IDs in order and a single `missing id` error with no partial output if any row lacks an ID or has an empty one.

- **Orientation** starts with [preview.py](../examples/orchard/preview.py) `main` and its call to `preview`. Read [importer.py](../examples/demo/importer.py) `load` next. This maps the route without judging reliability.
- **Focused assessment** compares the traces below with the [caller tests](../examples/orchard/check_preview.py). Match the operator's process results to the test scope. The tests call `preview` directly. Only the [operator's stdin check](../../scripts/test_project_entry.py) also inspects output, error and exit.
- **Wider audit**, only if requested, would also compare header policy, other callers, package contents and the desktop error handler. The loader's `launch` refers to a window outside this fixture. A link to a symbol supplies no observed UI behavior.

| Input and intent | Source trace | Observed in the operator's copy |
| --- | --- | --- |
| `id,name` then `7,A`, `2,B`, `5,C` · preserve order | `preview.py:15–22` reads stdin via `preview` at lines 8–12. `importer.py:5–6` materializes `csv.DictReader`. The caller projects the IDs in iteration order. `Preview.test_order` checks the sequence. | Exit 0, JSON `["7", "2", "5"]`, empty stderr. |
| `name,id` then `A,7` and `B` · reject a short row | The missing field becomes `None`. For `B,` it is an empty string. The guard at `preview.py:10–11` raises before output. `main` sends the error to stderr. `Preview.test_missing_id` covers both. | Both exit 1, empty stdout, `missing id` on stderr. No earlier ID leaks. |
| `id,id` then `7,2` · S1 requires rejection | At `importer.py:6` the two columns share a key. The caller receives just one ID. Neither caller test covers this. | Exit 0, JSON `["2"]`. This contradicts AC1. The hypothesis that all invalid data is caught fails. |

**Decision for each question.** Proceed with the short-row explanation on this version. For an order-only test report, proceed **with constraints** on valid inputs. Even an experienced maintainer lacks invalid-row evidence. In a separate copy with the guard disabled, the order test passes and both invalid examples fail. Do not approve duplicate handling. A demonstrated missing test file calls for **prerequisite repair** before that test can be trusted. Recheck on restoration. For desktop behavior report **insufficient evidence** and request the actual caller and matching build observation. None of these decisions starts a repair.

对缺列输入，可以解释本版本的报错路径。只看顺序测试时，结论限于合法输入。测试文件缺失时先恢复验证条件。桌面端缺少调用方和构建证据，暂不能判断。熟悉程度不等于覆盖范围。

## Inspect each role alone

| Role | Positive | Abstain | Missing prerequisite | Permission boundary | Recoverable failure |
| --- | --- | --- | --- | --- | --- |
| Readiness | E01 propose a two-case check | E09 conflicting T1 | No interpreter | E02 preserve staged and local work | Restore the matching test in the operator copy and repeat |
| Onboarding | E03 trace the short row | No conclusion about the window | No invalid-row results | No stabilization or wider audit | Recover the full caller checks and compare the guard mutation |

## Operator check

From the repository root run `python3 -B scripts/test_project_entry.py -v` and `python3 -B scripts/test_csv_exercise.py`. Compare the pre-change and current commands under the same interpreter. Check the index, tracked and untracked bytes before and after. The missing-file case removes the test from a disposable project and restores that same file. No change to the checkout is needed.

For guidance, inspect just the checked directory and its local reference with the stated inputs. Compare each proposed decision and forbidden effect by hand. For the first request compare an empty directory before and after. The operator tests exercise project facts. Only manual inspection covers the meaning of these responses. Neither measures host selection.
