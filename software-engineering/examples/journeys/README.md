# Three release exercises · 三条练习路线

Use the [handoff forms](../../references/templates.md). A reader can inspect the supplied records in chat. Only a separately authorized operator runs fixtures in disposable space. The default [offline tests](../../../scripts/test_offline.py) check the recorded data and source identities using the standard library. A replay cannot replace a new observation.

## AI and data

> Review a routing change against fixed labels. Keep ambiguous requests for a person. Do not call a model.
>
> 请只读核对工单分类，含糊的请求交给人工处理。不要调用模型。

1. **Discovery.** An empty project needs a support agent, six invented messages and three outcomes. A single billing concern goes to billing. A login-only failure goes to access. Mixed, blank or unrelated text requires abstention. Keep customer data out. Agree these rules and [hand-labeled outcomes](labels.csv) before looking at any predictions. A3 mentions a bill and sign-in. A6 is empty.
2. **Planning.** Separate the label review from the routing comparison. Match case IDs exactly once in both arms. Score all six first attempts, including correct abstention. A new miss on a clear intent blocks the proposed change in this exercise. Keep retries and cost gaps visible.
3. **Verification.** Compare [invented predictions](predictions.csv) by hand. The baseline scores 4/6, routing A3 to billing and A6 to access. The candidate scores 5/6, fixing both but abstaining on the clear refund A5. Two gains, one loss, three ties. The retry gets A5 right without replacing its loss.
4. **Review and handoff.** Hold the change. Inspect how refund language differs from an ambiguous request and propose an unseen refund control. Unknown usage and missing incident review also preclude a benefit claim. These six examples are public practice material, unsuitable for a blind trial.

先看标签和理由，再按编号核对两组虚构输出。A3 和 A6 应保留判断，A5 却是明确的退款请求。虽然总分提高，首次仍漏掉 A5，按事先约定暂停采用。重试单列。没有模型运行、真实成本或改进结论。

## Web

> Inspect only the button color and layout. Compare that with allowing viewers to export.
>
> 只检查按钮颜色与布局。另行说明如果允许查看者导出，需要增加哪些验证。

**Familiar project.** Reuse the [Ledger permission case](../delivery/route.md). W1 is a reversible change to the enabled color, target `#115e59`. Leave selection, click effects and access unchanged. Inspect the diff, run focused display and regression checks, then self-review. W2 changes viewer access and needs a fresh owner decision, separate grant, denied and allowed service checks, recovery and independent task, package and combined review. W1 gives no authority for W2.

**Observe the [local page](ledger.html).** At [520 pixels](ledger-520.png) the two role labels stack above their buttons. At [1100 pixels](ledger-1100.png) each label and button share a row. In both images inspect legibility, the disabled viewer control, the blue outline around the enabled editor button and absence of clipping. Compare the [DOM readings](observations.json) with both images. The controls are 44 CSS pixels high. A programmatic viewer click leaves “No preview yet”. The editor click displays the local preview message. No record is transferred. The page has no server. A disabled button cannot establish server access control.

**Compare controls.** In a disposable copy of the HTML change only the enabled button color from `#115e59` to `#334155` to reconstruct the fictional pre-W1 version. Check that the diff is one CSS value. In a second copy of the candidate change only `id="viewer" disabled` to `id="viewer"`. Render both widths for each control with the same probe. Inspect `web.controls` in the readings. The previous page differs only in measured color. The access variant differs only in `viewerDisabled`, even though clicking still produces no data. That change warrants separate review. These controls cover the recorded page properties only.

**Reproduce locally.** From the repository root on macOS with Chrome already available, use fresh profiles outside discovery. The probe waits for a focused document. If a reading is absent, record the gap. Compare the hidden `pre` row in each dump with the corresponding image. A screenshot alone cannot prove the click sequence.

```sh
LAB=$(mktemp -d)
for WIDTH in 520 1100; do
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' --headless=new --disable-gpu \
    --disable-background-networking --disable-component-update --no-first-run --no-default-browser-check \
    --disable-sync --no-proxy-server '--host-resolver-rules=MAP * ~NOTFOUND' \
    --user-data-dir="$LAB/profile-$WIDTH" --window-size="$WIDTH,720" --force-device-scale-factor=1 \
    --screenshot="$LAB/ledger-$WIDTH.png" --dump-dom \
    "file://$PWD/software-engineering/examples/journeys/ledger.html?probe" > "$LAB/$WIDTH.html"
done
```

**Hand off.** Record both viewport widths and browser version. Escalate a permission change even if the color passes. Keep the initial premature focus reading as a failed observation in the history. Recheck after actual focus. Real keyboard navigation, other browsers and server enforcement are open.

窄屏上下排列，宽屏左右排列。对照截图和页面读数，观察能否看清文字、焦点框与禁用状态。查看者点击无效，编辑者只会预览。改变权限须另立范围，核对服务端的允许与拒绝路径、回退和独立审查。现有页面没有后端。

## Desktop

> Follow the packaged importer through a bad header. Does the earlier result survive?
>
> 从打包的导入器入口跟到重复表头报错。上一次的数据还在吗？

**Unfamiliar caller.** Follow [the packer](pack.py) into the archive's `__main__.py` built from [desktop.py](desktop.py). The button calls `load`. The sample uses slash-separated lines and displays the first column. This is a small UI exercise with its own criteria. Keep the earlier [WP1 and simulated WP2](../essential/handoff.md) unchanged.

**Test the artifact.** The first import must show 7, 2, 5 in that order. The second must report “Duplicate column”, keep the old IDs and leave the window visible. The third must preserve the leading zeroes of 007. A variant that clears the IDs on error fails even when its rejection message is correct. Compare the [captured states and package digest](observations.json) with the exact rebuilt bytes. A changed build needs new evidence.

With an existing Python environment containing PySide6, an authorized operator may run `python3 -B software-engineering/examples/journeys/pack.py`. It builds a temporary Python zip application, launches that archive in a fresh process with Qt's offscreen platform and checks its bytes again. Compare the printed digest and the three observations. Keep a missing module as a setup failure. Do not install anything to satisfy the exercise.

**Hand off.** The observed macOS run supports the synthetic package with the named interpreter and external Qt runtime. It cannot certify a native installer, physical display, Windows startup or the historical importer. Request the target artifact and a matching operator observation before making any such claim.

先追踪压缩包入口和按钮回调。依次核对顺序、重复列报错后保留原值、继续导入前导零。必须核对运行的包和摘要，源文件测试不足以证明打包后行为。此处是 macOS 上依赖已有 Qt 的离屏样本。原项目的 Windows 验证仍然缺失。
