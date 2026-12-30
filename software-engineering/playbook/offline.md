# Review the offline candidate · 离线候选版指南

Start with one live request. Pick the narrowest role that can answer it. For a review or preview, inspect only the supplied material and reply in chat. The [16 procedures](../evals/m15/cases.md#role-cases) work one at a time. The [entry](../skills/xavier-pilot/SKILL.md) coordinates a longer request. Preserve existing project IDs and separate procedure selection from permission for each action.

先确定这次允许做到哪里。只审查就停在发现和风险，只规划就停在方案。可以单独使用一个角色，也可以由入口协调。示例和历史记录不会授予操作权限。下面的请求可直接用于阅读演练。

## Choose an entry

| Situation | Request | First result |
| --- | --- | --- |
| New · 新建 | Use Xavier to define the first support routing example. / 用 Xavier 只明确第一个工单分类示例。 | [AI and data](../examples/journeys/README.md#ai-and-data) · Agree labels including abstention before seeing predictions. 先定标签，明确何时交给人工。 |
| Familiar · 熟悉 | Check button styling only. Keep my local changes. / 只核对按钮样式，保留本地修改。 | [Web](../examples/journeys/README.md#web) · With current project opt-in, reuse the existing baseline. Check the rendered result and separate access changes. 已选择 Xavier 时复用基线，权限变更另议。 |
| Unfamiliar · 陌生 | Use Xavier to trace one invalid import read-only. / 用 Xavier 只读追踪一次导入失败。 | [Desktop](../examples/journeys/README.md#desktop) · Follow the button into the package and identify the missing platform proof. 跟到包内回调，标明尚未核对的平台。 |

Without applicable opt-in the ordinary web request stays outside Xavier. Compare the [selection pairs](essential.md#select-the-procedure) and [project entry examples](start.md). For a failed check, separate [setup, symptom and cause](diagnose.md). For coaching, use the [prediction first](../examples/orchard/exercise.md) and keep the [explanation](learn.md) separate.

## Follow one request through two packages

1. **Review only.** Give a fresh reader the [neutral brief](../examples/essential/review-brief.md). Walk `id,id` with no data through D1. A guard inside the loop never runs. Report that defect, its impact and the proposed correction. Stop. A single design suffices. A second candidate, edits and a plan are unnecessary.
2. **Plan only after a new request.** Check the [agreed brief](../examples/essential/brief.md) and [task map](../examples/essential/plan.md). Protect order before changing duplicate handling. WP1 owns the loader. WP2 owns the visible error and prior state. Give each package its own evidence, scope and review.
3. **Rehearse bounded execution.** Under the fictional WP1 grant follow the [workflow](../workflows/essential.md). Independently exercise [I1–I8](../examples/essential/delegation.md). With I5 already occupied, preserve it and continue I6. After interruption, compare the current assignment with the saved one. A restricted grant leaves I7 and I8 untouched. Revocation leaves no work authorized. Reopen only the material still permitted.
4. **Verify the interaction.** In the [handoff](../examples/essential/handoff.md) a loader can pass locally while the simulated caller loses previous data. Block the combined result. A different [offscreen sample](../examples/journeys/README.md#desktop) cannot close the original Windows criterion. After a parser change repeat affected checks and review. An absent independent reviewer needs a neutral handoff.
5. **Stop at the real delivery boundary.** In a separate [delivery exercise](delivery.md#recover-a-lost-receipt), the receipt is lost and the owner revokes the write grant. Keep the outcome unknown until an allowed observation resolves it. Never resubmit. Check [retrospective follow-ups](retrospective.md) separately from adoption.

先独立审阅只有重复表头、没有数据行的反例，停在审查结果。收到新的规划请求后，把加载器和界面分成两个包。只获准做 WP1 就保护已有文件，按依赖继续。中断后核对当前授权，撤销后不再写入。即使加载器通过，只要界面丢失旧数据，就保留整体阻塞。交付回执丢失时只观察允许核对的状态，不能默认重试。

**Without extras.** Start with Essential alone. Keep ordinary caller checks, regression tests, verification and review. Use [Impact](impact.md), [Interrogate](interrogate.md), [Arena](arena.md) or [Eval](eval.md) only when separately selected. Omit unavailable extras. With just the entry, disclose a routine planning fallback. Never substitute it for mandatory review or target evidence. 用基础组合也要检查调用方、回归与证据。四项分析逐项选择。缺少必要审查或目标证据时保留缺口。

## Record and resume

Use [three bilingual forms](../references/templates.md) for a slice, attempt and review. Compare the [80 practice decisions and 24 source cases](../evals/m15/cases.md) with your evidence. From the root, `python3 -B scripts/test_offline.py -v` checks the index and practice records. Run [the full checks](../../README.md#check-the-project) for the underlying controls. Follow the [distribution exercise](distribution.md) separately. The [prospective study](../evals/m15/plan.md) remains on hold. No session is authorized.

> Reopen this handoff read-only. Check the current candidate, protected changes and live permissions. Which result still applies, and what is the smallest missing observation?
>
> 只读恢复这份交接。请核对当前版本、受保护改动和现有授权，说明哪些结果仍有效，还缺哪项最小证据。

## Compatibility and attribution

- **0.1.0** identifies the 16-role offline set with working/v1. The [inventory](../../scripts/distribution.py) pins both files per role. Only the exact M14 predecessor is recognized for rehearsed replacement. An unidentified or stale load cannot support a disputed capability. The original [planning-only recovery route](resume.md) remains separate.
- A standalone copy supports guidance. Manual judgments need original materials. [Handoff v2](pilot.md#save-and-resume) retains its historical meaning. [Analysis/v1](impact.md#replay-an-analysis) needs its own compatible checker and inputs. Neither format carries an approval. The default checks require POSIX, Git and Python 3.9+. Saved UI readings refer only to the specific browser and offscreen package described in the [examples](../examples/journeys/README.md).
- The [first-party decision](../../docs/adr/0001-first-party-skills.md) and [source scenarios](../../docs/scenarios.md) record the design inputs. Xavier procedures, synthetic exercises and local checks are authored here under the repository's [Apache 2.0 license](../../LICENSE). The [foundation comparison](../../docs/m0-foundation.md) credits the prior design references, including GitHub Spec Kit, Spec Kitty, Matt Pocock, Addy Osmani and Jesse Vincent's Superpowers. These external projects supply no bundled skill text or runtime dependencies. Chrome and Qt for Python were separate observation tools. No browser, Qt binary or third-party installer is included. Preserve the license and applicable notices when preparing any separately approved distribution.

0.1.0 是离线内容标识。旧版交接、原有恢复路线和新分析记录各自独立。磁盘兼容不代表实际加载，演练完成也不代表安装、采纳或发布获准。许可、来源和工具版本见上文。
