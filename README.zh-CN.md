[English](README.md) · **简体中文**　[上手](#重看一次失败的构建) · [技能](#选一组适合你的技能) · [练习](#三个问题你会怎么选) · [首版](docs/releases/0.1.0.md#中文说明)

![Xavier Pilot，一架小飞机沿着虚线航迹飞过夕阳下的群山](docs/assets/brand/xavier-pilot.webp)

# 你定航向，随时喊停

**Xavier Pilot** 帮你和 AI 编程助手约好这次做什么、做到哪一步。你可以只让它查问题，也可以让它按约定改代码。交接时，哪些结论有依据、哪些还要验证，都能逐项核对。项目包含 16 项技能和一个能单独运行的离线 Python 命令行工具。

`0.1.0 · 离线预览`　`Python 3.9+`　[Apache 2.0](LICENSE)　[还有哪些没验证](docs/roadmap.md#current-decision)

## 重看一次失败的构建

**Mac 上的测试全绿，程序却在 Windows 上启动失败。你会先看哪一行日志？**

![命令行输出节选。Windows 启动时找不到 import_view。日志分析成功，构建失败，根因待查。](docs/assets/demos/ci.gif)

在 macOS 或 Linux 等系统上，用 POSIX shell 进入仓库根目录，准备好 Python 3.9 或更高版本。下面的命令只读取本地模拟数据，用 Python 标准库就能跑，无需安装技能、登录账号、联网或调用模型。

```sh
D=software-engineering/examples
python3 -B scripts/pilot.py event workflow_run \
  "$D/run.json" --jobs "$D/jobs.json" \
  --target "$D/target.json" --brief
```

找找这行字 **analysis PASS · build FAIL**。日志分析顺利完成了，Windows 构建却依然失败。

<details>
<summary><b>展开看线索</b> · 为什么可以先放下“截图失败”这条报错？</summary>

1. 翻到[第 71 次运行的第 2 次尝试](software-engineering/examples/jobs.json)。Windows 任务 14 在第 4 步出错。日志第 3 行显示，`importer.py` 第 10 行找不到模块 `import_view`。
2. 截图失败出现在后面。程序可能还没来得及显示窗口。至于 Mac 上通过的测试，它检查的是数据行的顺序。
3. 下一步要对照打包文件清单和运行时的搜索路径。包里漏了文件、文件在但 Python 找不到，都可能导致同一种报错。[看看怎么区分这两种情况](software-engineering/playbook/diagnose.md)。

去掉 `--brief` 可以拿到 JSON。[保存交接记录](software-engineering/playbook/pilot.md#save-and-resume)后，下次打开新会话时就能核对上次的结论是否还适用。

</details>

## 这次让助手做到哪一步？

比如，拿到[这个 CSV 导入方案](software-engineering/examples/essential/review-brief.md)时，你只想知道它有没有漏洞。

> 请只审查重复表头的检查逻辑。如果整个文件只有一行 `id,id`，会发生什么？告诉我问题在哪，先别改文件。

方案把检查写在遍历数据行的循环里。文件只有表头，循环一次都不会执行，重复列名就这么漏过去了。回答到这里，审查就可以结束了。动手修之前，还有个问题值得问。**新文件导入失败时，屏幕上原来的数据还在吗？**

<details>
<summary>展开看从提问到交接的过程</summary>

```mermaid
flowchart TD
    A["做到哪一步？"] --> B["只审查"]
    B --> C["指出漏检，停止"]
    A --> D["只规划"]
    D --> E["列出计划，停止"]
    A --> F["已同意修改"]
    F --> G["检查读取和界面"]
    G --> H{"旧数据还在吗？"}
    H -->|否| I["报告丢失，暂缓交付"]
    H -->|是| J["注明版本和待测项"]
```

[六个基础技能的示例](software-engineering/workflows/essential.md)里，读取文件的代码通过了测试，模拟界面却提前清空了旧数据。因此[交接记录](software-engineering/examples/essential/handoff.md)里写着暂缓交付。接手的人要改代码、推送或发布，仍需核对当前授权。

</details>

## 选一组适合你的技能

不知道从哪里开始，可以先看 [Pilot](software-engineering/skills/xavier-pilot/SKILL.md)。想核对某个功能是否真的通过了验收条件，可以直接看[功能验证](software-engineering/skills/xavier-feature-verification/SKILL.md)。每个技能都是一份给助手用的操作指南。前面用到的命令行工具可以单独运行。

![四组技能逐组增加。Essential 有 6 个，Learning 有 8 个，Advanced 有 12 个，Complete 有 16 个。](docs/assets/diagrams/presets.svg)

| 组合 | 适合做什么 |
| --- | --- |
| **Essential · 6** | 让 Pilot 协调[需求梳理、规划、实现、验证和审查](software-engineering/playbook/essential.md)。 |
| **Learning · 8** | [接手陌生项目](software-engineering/playbook/start.md)，先[猜猜代码会输出什么](software-engineering/examples/orchard/exercise.md)，再[跟着代码找答案](software-engineering/playbook/learn.md)。 |
| **Advanced · 12** | [追踪影响](software-engineering/playbook/impact.md)、[复核发现](software-engineering/playbook/interrogate.md)、[比较方案](software-engineering/playbook/arena.md)或[评估一种做法](software-engineering/playbook/eval.md)。 |
| **Complete · 16** | 再加入[开工前检查](software-engineering/playbook/start.md)、[排查故障](software-engineering/playbook/diagnose.md)、[核对交付条件](software-engineering/playbook/delivery.md)和[复盘](software-engineering/playbook/retrospective.md)。 |

选组合只决定要复制哪些文件。要不要做专项分析、允许助手执行哪些操作，仍由你决定。可以先[读完整指南](software-engineering/playbook/offline.md)，或在[临时目录里练习复制和恢复](software-engineering/playbook/distribution.md)。实际使用的工具能否识别并正确加载这些技能，还有待验证。

## 三个问题，你会怎么选？

下面都是模拟练习。挑一个，先想好答案再展开。

<details>
<summary><b>AI 与数据</b> · 6 条工单，旧方案分对了 4 条，新方案分对了 5 条。换吗？</summary>

![六条工单的分类结果。新方案改对了 A3 和 A6，却漏掉了原本答对的退款请求 A5。](docs/assets/screenshots/routing.png)

**先不换。** 练习一开始就约定，原来能分对的明确请求不能再出错。新方案却漏掉了一条明确的退款请求。重试答对也要另记。[逐条核对两组模拟结果](software-engineering/examples/journeys/README.md#ai-and-data)。

</details>

<details>
<summary><b>网页</b> · “导出”按钮已经变灰，能证明数据安全吗？</summary>

![示例网页上，查看者的导出按钮不可用，编辑者的按钮带有焦点框。](software-engineering/examples/journeys/ledger-520.png)

**还得检查服务端。** 这张本地网页只能预览一条记录，无法证明服务端会拒绝越权请求。[对比不同屏幕宽度和权限变化](software-engineering/examples/journeys/README.md#web)。

</details>

<details>
<summary><b>桌面应用</b> · 导入出错，原来的 7、2、5 还在吗？</summary>

![离屏运行的 Orchard 示例提示列名重复，原来的 7、2、5 仍按顺序显示。](docs/assets/screenshots/orchard.png)

**还在。这个 Qt 示例保留了上一次的数据。** 截图来自另一个在 macOS 上离屏运行的示例。前面提到的 Windows 程序仍需单独验证。[跟着打包示例走一遍](software-engineering/examples/journeys/README.md#desktop)。

</details>

## 接着看什么？

- **排查问题**　[读 Issue 和构建日志](software-engineering/playbook/pilot.md#investigate-a-saved-issue-or-failed-workflow) · [检查 PR 里过期的审查意见](software-engineering/playbook/pilot.md#follow-up-on-a-saved-pull-request) · [找反复出现的故障](software-engineering/playbook/pilot.md#compare-verification-snapshots)
- **核对结论**　[验证一条验收条件](software-engineering/playbook/pilot.md#verify-one-criterion-without-losing-the-rest) · [恢复上次进度](software-engineering/playbook/pilot.md#recover-a-decision-in-a-fresh-session) · [比较相同条件下的结果](software-engineering/playbook/pilot.md#compare-saved-workflow-attempts)
- **了解设计**　[中文评阅稿](docs/xavier-pilot-review.html) · [架构](docs/architecture.md) · [场景](docs/scenarios.md) · [术语](GLOSSARY.md) · [实施计划](docs/implementation-plan.md) · [早期的只规划恢复流程](software-engineering/playbook/resume.md)
- **查看进展**　[离线用例](software-engineering/evals/m15/cases.md) · [评估索引](software-engineering/README.md) · [路线图](docs/roadmap.md)。实机测试仍在暂停中，实际效果和正式发布条件还需要验证。

## 运行项目检查

准备好 Git 和 Python 3.9 或更高版本，在 POSIX 环境的仓库根目录运行与 [CI](.github/workflows/checks.yml) 相同的检查。

```sh
python3 -B scripts/check.py
```

[参与贡献](CONTRIBUTING.md) · [给编程助手的说明](AGENTS.md) · [版本记录](CHANGELOG.md) · [致谢](software-engineering/playbook/offline.md#compatibility-and-attribution)
