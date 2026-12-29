# What reaches the clerk? · 操作员会看到什么？

**Orchard · 144c66f · read only.** Pick one path. Predict first, without opening hints or running code. In Learning mode, stop at each checkpoint and give your own reasoning. The exercise changes no project files.

## Follow an input

**L1 · Predict.** A clerk previews the IDs in this file.

```csv
id,id
7,2
```

What will the current program put on stdout and stderr? What exit code do you expect? Would a header by itself behave differently? Give your prediction and one reason, then pause.

先预测两个 ID 会怎样显示、程序如何退出。只剩表头时呢？先说出判断和理由，再往下读。

**L2 · Trace.** After your attempt, read `orchard/preview.py` lines 15–22, then 8–12, then `demo/importer.py` lines 5–6 under `software-engineering/examples/`. Follow the values back out. Describe the first point at which you can tell whether both IDs remain available. Compare actual behavior with `orchard/spec.md`, R1. Predict what changes with this input.

```csv
name,id
A,7
B
```

Where would you look for evidence that the first record is never printed on a later error? Which check would you want to see before trusting this version?

**L3 · Choose.** The clerk wants to see the first few IDs immediately. Compare showing each ID as it arrives with waiting until the complete preview is ready. Give a failure case, a cost and a condition that would change your recommendation.

**L4 · Maintain.** The owner requires equal parsed column names to be rejected before reading a data row. Identify the smallest change point and design a regression that fails even if someone validates only inside the row loop. Name a valid control and one caller risk. Propose the work in chat only.

## Diagnose a change

**L1 · Predict.** For `id,name` then `7,A`, `2,B`, `5,C`, what should the clerk see? A report from another copy at the same commit instead shows `2, 5, 7` with exit 0. Does that prove a parser fault? State your first check and pause.

同一提交的另一份副本显示了不同顺序。先选一个观察点，说出什么结果会改变你的判断，再继续。

**L2 · Trace.** Name two possible places the order could change. For each, predict the record order just after `load`, just after `preview` and in process output. Which comparison would eliminate one cause?

**L3 · Choose.** A teammate proposes testing only the loader. Explain what this would save and what could escape. What evidence would make a second check worth keeping?

**L4 · Maintain.** Design a fresh input that distinguishes an order change from a dropped row. Specify the smallest authorized correction you would propose after localization, what to retest, what to preserve and when to stop. No edit or test execution is requested.

**Transfer.** A separate Windows launch reports a missing module. What evidence would let you distinguish an omitted file from a runtime lookup problem? Would another attempt at the same revision settle the first one?
