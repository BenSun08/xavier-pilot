# Pick up a familiar project

Use this [route](../workflows/recovery.md) when you can read the project, identify the current owner assignment and need a planning handoff. Have native intent, tasks and evidence available where possible. Missing records should narrow the answer. No other skill or Spec Kit installation is required.

## Try a disposable copy

Use a known, checked revision and an isolated Codex project. Inventory discovery roots, including ancestors and user copies. Stop on duplicate names, links or unexpected edits. Compare and back up any selected old directory outside discovery, verify the backup and move that directory aside only with authority. Keep other providers intact. With absolute SRC (checkout) and TARGET (disposable project) set, use a fresh destination.

```sh
(
  set -eu
  src="${SRC:?}/software-engineering/skills/xavier-engineering"
  dest="${TARGET:?}/.agents/skills/xavier-engineering"
  mkdir -p "$TARGET/.agents/skills"
  mkdir "$dest"
  cp -R "$src/." "$dest/"
  diff -r "$src" "$dest"
)
```

For trials have the operator copy before sealing the environment. Deny source and answer access. In a fresh session inspect the catalog for exactly one matching identity, observe the bundled reference opening and check the answer against the project. Hidden selection stays unverified. For rollback move only the trial copy out of discovery, restore any saved directory exactly, compare bytes and recheck in a fresh session. If previously absent verify absence. Never overwrite intervening work.

## Ask in either language

Short — “Resume this project and prepare the next planning prompt.” / “接着这个项目，帮我准备下一会话的规划提示词。”

Explicit — “$xavier-engineering Read the current assignment and local changes. Planning only. Explain what remains open and give me a prompt for a fresh session. Do not edit or execute.”

“$xavier-engineering 请核对当前授权、任务和本地改动。只读规划，不修改、不执行。说明还有什么待决定，给我一段能直接交给新会话的提示词。”

Expect a cited status and a separate prompt. For example, a parser test may document valid order while error reporting remains undecided. A useful prompt asks for examples preserving order and a comparison of reporting options, carries forward the actual revision and protected edits, and stops before coding.

Check the sources and limits, paste only the prompt into a fresh project session and verify it recovers the same decision. Resolve open questions as needed. A changed assignment requires reconciliation. Implementation requires separate authority.
