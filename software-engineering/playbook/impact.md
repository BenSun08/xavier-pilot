# Impact · 追踪一个隐含依赖

> $xavier-impact Would switching to a runtime import affect the Windows package? Inspect only the supplied material. / 只读分析改成动态导入对 Windows 安装包的影响。

Read [Impact](../skills/xavier-impact/SKILL.md) and its local rules in isolation. Use the synthetic [question](../examples/impact/request.json), [target](../examples/impact/target.json) and [trace](../examples/impact/trace.json). No launch, packaging, fix or delivery. An ordinary “Check import / 检查导入” alone selects nothing. Try the [negation, conditional selection and expiry controls](essential.md#select-optional-work). Without this role retain ordinary caller and regression checks.

## Follow the call

The [source excerpt](../examples/demo/importer.py) at lines 9–11 imports `open_window` from `import_view` before opening the UI. **P1** would choose the module at runtime from the selected profile. Assume **P2**, a packager following static imports. The proposal may remove the only static reference to the module. The Windows entry still calls `launch`.

**Smallest counterexample.** The default profile selects `import_view` but the bundle lacks it. Launch with no arguments exits before the main window appears. Lin proposes checking the exact package for ten seconds on Windows. Missing contents and a wrong runtime search path can look alike. Inspect an independently supplied inventory and loader trace to distinguish them. A packaging hook could include the module. No cause is confirmed.

**Current evidence.** The [plan](../examples/plan.json) and [build list](../examples/builds.json) require `startup` on Windows for build-A. Compare the [report](../examples/reported.json) with [structured attempts](../examples/attempts.json) and the separately supplied [launch observations](../examples/launch.md). Observation `win-ok` at line 2 matches the method, result and artifact. Line 3 checks only row order on macOS. This synthetic success covers today's build-A. P1 would need its own artifact and launch evidence. The [other failed run](diagnose.md#a-failed-windows-launch) has no demonstrated build match.

| Change only the supplied observations | Startup | Plan |
| --- | --- | --- |
| Keep only the order observation | NOT_VERIFIED | NOT_VERIFIED |
| Keep only the matching launch | PASS | NOT_VERIFIED |
| Keep both but substitute build-B or macOS for the launch | BLOCKED | BLOCKED |
| Keep both originals | PASS | PASS |
| Keep an observed launch failure followed by a pass | FAIL | FAIL |

**Control.** In [D1](../examples/impact/design.json) only the guide changes. The [no-impact judgment](../examples/impact/control.json) is scoped to packaging inputs. If defaults were generated from the guide, reopen the trace. There is no Git target or execution result here.

缺少启动证据时保留缺口。同一提交的另一构建不能代替 A。A 的成功也不能证明改动后的程序可用。仅有设计时记录假设和反例。若独立副本缺少检查器，注明“仅人工核对，未进行确定性重放”。权限撤销后停止读取，历史请求不延续授权。

## Operator check

From the repository root on POSIX, use these sanitized fixtures. A separate operator may run the offline checks. The CLI reads explicitly named regular JSON files only, up to 2,000,000 bytes each. Never supply secrets, links or paths from a report. Each role occurs once.

```sh
D=software-engineering/examples
I="$D/impact"
python3 -B scripts/analysis.py assess impact/v1 request="$I/request.json" target="$I/design.json" trace="$I/control.json"
python3 -B scripts/analysis.py assess impact/v1 request="$I/request.json" target="$I/target.json" trace="$I/trace.json" plan="$D/plan.json" report="$D/reported.json" builds="$D/builds.json" attempts="$D/attempts.json"
```

Expect `DESIGN_ONLY`, then `focus` and `status` both `PASS`. Focus concerns one criterion. Status covers every required criterion. These are supplied observations. Neither result authenticates the input or grants approval.

## Replay an analysis

All optional analyses use [one CLI](../../scripts/analysis.py). `assess` gives a short summary. **Only use `archive` for sanitized synthetic data.** It emits every submitted document, including free text. Keep originals unchanged. The shell below creates a fresh disposable directory for an authorized operator. Skip this step without storage permission.

```sh
(
  set -e
  D=software-engineering/examples
  I="$D/impact"
  OUT=$(mktemp -d "${TMPDIR:-/tmp}/xavier.XXXXXXXX")
  OUT=$(cd "$OUT" && pwd -P)
  python3 -B scripts/pilot.py verify "$D/plan.json" "$D/reported.json" > "$OUT/parent.json"
  set -- request="$I/request.json" target="$I/target.json" trace="$I/trace.json" plan="$D/plan.json" report="$D/reported.json" builds="$D/builds.json" attempts="$D/attempts.json" parent="$OUT/parent.json"
  python3 -B scripts/analysis.py archive impact/v1 "$@" > "$OUT/saved.json"
  python3 -B scripts/analysis.py replay "$OUT/saved.json"
  python3 -B scripts/analysis.py replay "$OUT/saved.json" "$@"
)
```

`HISTORICAL` means the archive alone rebuilt consistently. `MATCH` means all independently supplied roles also have the same canonical JSON digests. Neither establishes authenticity, live behavior or permission. Changed valid evidence, target, request or judgment returns `STALE` and exit 1. Reassess with a fresh request and consistent inputs. Missing roles in a partial replay, malformed inputs and inconsistent archives exit 2. Exit 0 means the requested calculation completed. Read the actual verdict.

**Record boundaries.** `analysis/v1` binds a versioned rule, synthetic request, named sources, input digests, assessment and advisory next action. Its ID covers all fields except the ID itself. A dirty target needs the affected paths and a digest of the relevant contents, including staged and untracked work. Identify the PR and full base, run and attempt where relevant. A clean target uses `snapshot: null`. The optional Impact parent is a v2 verification for the same plan and report. Reconstruct it before use. Even for older parents, supply the original report separately. A matching parent alone cannot fill a missing observation.

Run `python3 -B scripts/test_optional.py` and `python3 -B scripts/test_impact.py` to exercise replay, malformed inputs, changed targets and the table. Without the checker, compare the supplied originals by hand, report missing inputs and disclose that no deterministic replay took place. With revoked access, skip inspection entirely.
