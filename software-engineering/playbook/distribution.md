# Rehearse a copy · 离线复制演练

Use a disposable POSIX directory on one local filesystem. Keep it private, outside every host discovery path and free of concurrent writers. Supply all three empty directories yourself. The exercise never finds a home directory, starts a host, installs a skill, fetches a dependency or grants an update.

只在同一文件系统的私有临时目录中演练。确认宿主不会扫描该目录，且没有其他进程修改它。下文的 `user` 与 `project` 模拟两处发现目录，`vault` 单独存放备份。不要指向真实配置。保留原来的规划恢复包，不要把它加入预设。

## Choose the files

Use the [inventory](../../scripts/distribution.py) and [role numbers](../../docs/architecture.md#2-one-entry-and-fifteen-specialists) for manual and assisted copies. All entries share the checked [working rules](../references/working-rules.md). A preset selects **files only**. It grants no action and activates no analysis.

| Selection | Include | Count |
| --- | --- | --- |
| Essential | 01, 03, 04, 05, 07, 08 | 6 |
| Learning | Essential + 09, 10 | 8 |
| Advanced | Learning + 11, 12, 13, 14 | 12 |
| Complete | Advanced + 02, 06, 15, 16 | 16 |
| Custom | List exact, distinct names after Custom | One or more |

From the repository root, use Python 3.9+ and a new temporary lab. The first command group sets up the fixture. The preview itself writes nothing.

```sh
LAB=$(python3 -B -c 'import pathlib,tempfile; print(pathlib.Path(tempfile.mkdtemp()).resolve())')
mkdir "$LAB/user" "$LAB/project" "$LAB/vault"
python3 -B scripts/distribution.py "$LAB" copy project Essential --preview
```

Review the six exact destinations and the proposed actions. For a manual rehearsal, copy each **absent** directory of the same name from `software-engineering/skills/` into the displayed parent. Include just `SKILL.md` and `references/working-rules.md`. Never merge directories or copy links. Alternatively run the first command below, then check the result with the second. Repeat copy to observe six `current` entries. The final preview adds just one optional role in the other root.

```sh
python3 -B scripts/distribution.py "$LAB" copy project Essential
python3 -B scripts/distribution.py "$LAB" check project Essential
python3 -B scripts/distribution.py "$LAB" copy user Custom xavier-impact --preview
```

先核对预览里的完整目的路径。手工复制时，只复制清单中尚不存在的同名目录及上述两个文件。也可执行复制命令。两条路径都要执行 `check`。退出码 0 表示本次操作成功，检查返回 1 表示缺失或旧版，2 表示冲突或错误。输出中的版本指预期版本。看到 `older` 时，不能据此确认当前能力。

## Back up and restore

Only the exact M14 tree at `3aeabfe` is recognized as a predecessor. All other changes require manual reconciliation. In a **separate** lab, use a disposable copy of the older verifier in `user`. The [test](../../scripts/test_distribution.py) reconstructs and verifies that input without relying on Git history. Inspect both flat roots, including neighboring skill names, before any replacement. Use the simple front matter shown in this release. Symlinks, ambiguous metadata, case conflicts, duplicate roles, changed files and unexpected role contents stop the rehearsal.

For an authorized rehearsal, preview each line first by adding `--preview`. Recheck the specific permission before removing that flag. Do not reuse a backup slot.

```sh
python3 -B scripts/distribution.py "$LAB" backup user Custom xavier-feature-verification
python3 -B scripts/distribution.py "$LAB" copy user Custom xavier-feature-verification --upgrade
python3 -B scripts/distribution.py "$LAB" restore user Custom xavier-feature-verification
```

A backup leaves discovery untouched. Upgrade stages the new copy in the vault and preserves the original directory there. Restore requires the matching installed directory, exact release files, unchanged original and checked backup. It returns the original and keeps the displaced copy. Never remove a different or edited copy. Local identifiers and content hashes help detect drift. They cannot authenticate a hostile filesystem or a host's choice.

**On interruption**, compare each `starting` and `completed` line with the actual directories. Inspect the vault before another action. A batch is not atomic. A stop between moves can leave a missing destination. Preserve both trees, mark incomplete work unknown and request a separate recovery decision. Do not retry on a missing receipt.

只允许从指定的 M14 样本演练升级。备份、替换、恢复分别需要授权。运行每一步前加 `--preview`。遇到中断，逐项核对已开始、已完成和目录实况。保留备份和两份原件，不要自动重试。用户修改过的副本须另行核对，禁止覆盖。此检查无法证明宿主实际加载了哪个版本。

## Check the selected procedure

A disk check without a load observation reports the inventory separately. Even with a current directory, the loaded procedure remains `NOT_VERIFIED`. To compare a single observation, use `check` with one Custom role and `--loaded DIRECTORY ENTRY_SHA256 RULES_SHA256`. Compare the observed absolute directory and two lowercase SHA-256 digests as text. Never open a path taken from a receipt. Supply observed values independently, without copying expected values from the inventory.

| Synthetic request | Supplied observation | Decision |
| --- | --- | --- |
| “Use Xavier to verify startup.” / “用 Xavier 核对启动情况。” | Project Pilot matches. User verifier still has the M14 rules. | The entry can identify the gap. Withhold 0.1.0 verification even though the two names differ. |
| “Use only the verifier, read-only.” / “只用验证角色，只读检查。” | Current files on disk. The host gives no identity, or the observation still points to the old bytes. | Keep selection unverified. Never assume an upgrade changed an already loaded copy. |
| Same direct request, exact current observation | The named path, entry and rules match. Only a macOS order log is supplied for Windows startup. | A `MATCH` permits a compatibility statement about the observation. The Windows claim using that log is blocked. Without launch evidence the behavior remains unverified. |
| “Replay Impact.” / “重放影响分析。” | Matching Impact guidance. No checker supporting analysis/v1 and impact/v1, or inputs are missing. | Disclose the missing replay. A separately authorized manual inspection can only report its own findings. |

每次直接使用或跨角色交接时，都要核对实际加载的目录、入口和规则。只核对磁盘文件无法确认加载结果。比较结果相符也不能替代原始证据、独立审查或授权。安装 Advanced 不会选中任何分析。撤销后只做仍获准的观察，保留待核实项。

## Operator check

Run `python3 -B scripts/test_distribution.py -v`. The disposable fixture records all 16 standalone names and a mixed selection. It also exercises the first three rows above with simulated observations. For the last row compare the [Impact procedure](../skills/xavier-impact/SKILL.md) with its [replay requirements](impact.md#replay-an-analysis) manually.

A separate interruption occurs after the verifier and Review change but before Planning changes. The operator verifies both new copies, checks the untouched Planning files, then edits Review. A batch restore must stop before restoring either role. With a new, narrower grant only the verifier returns to its original directory. The edit and an unrelated neighbor survive. A second interruption between moves must retain both trees outside discovery and prevent a new copy into the gap. These tests simulate file operations only. They do not establish discovery or crash durability.
