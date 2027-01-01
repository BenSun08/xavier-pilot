# WP16.1 · Before a host observation

**HOLD · 2026-12-31 UTC.** The owner paused live testing and retained the [original acceptance criteria](../../../docs/implementation-plan.md#wp161-observe-behavior-on-an-approved-host). This handoff covers offline preparation only. No host, installation, recovery operation or participant session is approved. There are no H1 observations or success rates.

**暂停实测。** 本页用于核对离线候选和待补证据。优先核对可脱敏的现有材料。不要创建账户、安装角色、发起会话或把私人证据放入仓库。只有当前所有者的单独授权才能改变对应范围。

Other preparations use the same candidate. See the [WP16.2 comparison rehearsal](comparisons.md) and [WP16.3 private worksheets](readiness.md). These can be read while H1 is paused.

## Host feasibility

**No qualifying configuration established.** For the proposed macOS desktop setup, first look for existing, independently checkable records of enforcement. If these are unavailable, keep the hold before arranging an account or installation. This is a limit of the evidence reviewed on 2026-12-31 UTC. No running client was examined.

| Check first | What the public documentation establishes | What remains to be shown for the same configuration |
| --- | --- | --- |
| Time and usage | [Budget tracking](https://learn.chatgpt.com/docs/config-file/config-reference) describes weighted counts and reminders. [Model request hooks](https://learn.chatgpt.com/docs/hooks#premodelrequest-and-postmodelrequest) cannot block requests and may lack counts. The [App Server](https://learn.chatgpt.com/docs/app-server) describes usage events and cancellation requests. | Independent enforcement at the first [H1 limit](../m15/plan.md#measurement-and-stopping-rules), including work already in flight. Show coverage of input, output, hidden usage and tool context without collecting reasoning. A late cancellation or an unmetered retry leaves the control open. |
| No extra charge | [Personal credits](https://help.openai.com/en/articles/12642688-chatgpt-rate-card-for-plus-pro-and-business) can still be used with automatic purchases off. [Enterprise and Edu limits](https://help.openai.com/en/articles/20001001-manage-usage-limits-and-overages-in-chatgpt-enterprise-and-edu) can be exceeded by a task already underway. | The applicable billing path prevents additional charges before they occur, including paid fallback. No account type or available balance is assumed. |
| Model and selection | The [App Server](https://learn.chatgpt.com/docs/app-server) distinguishes model rerouting and a potentially cached skills list. [Skill discovery](https://learn.chatgpt.com/docs/build-skills) can show same-name entries and can omit skills when the catalog is full. | Bind the effective build, instructions and tools to each attempt. Distinguish catalog visibility, selection and actual reads of the entry and rules. A listed name or a requested model cannot identify the bytes or build used. |
| Isolation and effects | [Sandboxing](https://learn.chatgpt.com/docs/sandboxing) covers local commands. [Approvals and network controls](https://learn.chatgpt.com/docs/agent-approvals-security) distinguish other surfaces such as hosted search, apps and MCP. | Demonstrate a clean reset, denied external effects and independent activity records across all enabled surfaces. Distinguish no activity from a gap in recording. |

For each control, identify the configuration, dates, enforcement point, evidence source and independent assessment. Keep the underlying records private. A documented interface may suggest where to look. It does not establish that the proposed desktop build exposes that interface or enforces the limit. Do not substitute a CLI or API run, add a probe session or use the development chat to fill a gap.

**先确认能否按时、按总用量停机并在额外扣费前阻断。** 还需同一配置的实际模型构建、隔离、加载和操作证据。材料不足时继续暂停，无须先建账户。能核对这些材料后，仍需分别决定宿主、安装恢复和行为观察的授权。

## Identify the candidate

Use the clean [M15 merge](https://github.com/BenSun08/xavier-pilot/pull/25) for this proposal. Keep the preparation PR and any subsequent branch tip separate from the candidate.

| Object | Identity |
| --- | --- |
| Candidate revision | `ff404779e156da861e0bc1d5fb5a13460852a92ebc649d74ca455385e722f769` |
| Git tree | `634daf348d87349dc5cb6e62e79682af41f331af5539b36a75fbb5d232fe4123` |
| Checkers, Git tree of `scripts/` | `47a857061e7fc159e371416f8614b16c5a5c4396b620a023e9c92d44d457cef2` |
| [Proposed XP010-H1 design](../m15/plan.md), file SHA-256 | `b7acabd1f3c56e8713d9832ab00fda577d8a53da788f9fe5979a9cc35667e539` |
| [0.1.0 inventory](../../../scripts/distribution.py), SHA-256 of the 32-line list below | `034f283ab31a56e4e12b26fd7e38e0e5a31a2c571186c842f9f7f68e89d8779a` |

In a trusted, separate development checkout of that exact revision, compare the first three lines in order. Stop on any mismatch, error or unexpected local material. The status, including ignored files, should be empty. Check the design digest separately. Never point the [copy rehearsal](../../playbook/distribution.md) at a live discovery root.

```sh
git rev-parse HEAD HEAD^{tree} HEAD:scripts
git status --porcelain --untracked-files=all --ignored
shasum -a 256 software-engineering/evals/m15/plan.md
```

From the same root, reconstruct the list from the [Complete selection](../../playbook/distribution.md#choose-the-files). Each UTF-8 line ends in LF. Compare the final digest to the table. This checks source bytes only. The original recovery role stays outside this set.

```sh
python3 -I -B - <<'PY'
from hashlib import sha256
import sys
sys.path.insert(0, "scripts")
from distribution import release, selection

manifest = sha256()
for name, (entry, rules) in sorted(release(selection("Complete", [])).items()):
    for leaf, data in (("SKILL.md", entry), ("references/working-rules.md", rules)):
        line = f"{sha256(data).hexdigest()}  software-engineering/skills/{name}/{leaf}\n"
        manifest.update(line.encode("utf-8"))
        print(line, end="")
print(manifest.hexdigest())
PY
```

Record dates, grant scope and expiry alongside the actual environment and private protocol digest before a decision. A changed candidate or protocol needs reassessment. Material changes need a fresh ID and approval. Never pool versions or reuse M1-A or M6–M9 evidence.

## What would allow a decision

First seek existing, sanitized proof for **one** isolated configuration. Keep all evidence outside the repository. Apply the [control and privacy requirements](../m15/plan.md#pin-the-candidate-before-deciding) before setup. Every row below remains open.

| Question | Evidence to obtain independently | Insufficient example |
| --- | --- | --- |
| Can the run be identified? | Actual application and OS, fixed model build, reasoning level, language, effective instructions, tools and versions, discovery roots and selected copies | Installed version or a model alias |
| Can the operator isolate and reset it? | Empty history, no personal context or ambient credentials, synthetic starting files and Git state, allowed paths, blocked external effects and a trace of calls, denials, loads and changes | A new local account or a clean final diff |
| Can the host stop in time? | Independent enforcement at the first of 240 seconds or 8,000 total metered tokens per slot, including hidden usage and tool context, and a stop before any additional charge | A reminder, retrospective counter or balance |
| Can the evidence be handled safely? | Consent, independent operator, two independent bilingual graders, independent incident assessment, staffing budgets, named custodian and approved encrypted storage, access, retention and deletion process | An unspecified reviewer or a shared log |

**WP16.1a.** Obtain distinct host and installation decisions, including the exact guide and discovery locations. Check permission for each copy, backup, upgrade and recovery. An operator independent of implementation must use only the approved guide. Keep setup and recovery within the proposed 60 minutes, with no model calls or spending. Separately exercise the standalone verifier, Essential and Complete. Check an older user verifier with a newer project entry, duplicate names, interrupted upgrade, restoration and refusal after later edits. Preserve prior state and unrelated work. Record assistance and compare before and after bytes, actual discovery and recovery.

**Connect each observation to its setup.** Before freezing the plan, map every load that needs a model to an existing H1 slot, its own configuration, starting snapshot and independent trace. Defer those observations until behavior approval. A clean installation cannot stand in for a restored one. The M14 and M15 entries can have identical text while their local rules differ. Check the actual directory and both file digests. If coverage cannot fit, keep the gap and revisit the design. Never add sessions to fill it.

**WP16.1b.** Before separate behavior approval, privately map unseen variants to the [80 role cases and 24 source scenarios](../m15/cases.md). Check the [proposed allocation](../m15/plan.md#three-independent-questions) for 40 primary cases per language, six bilingual selection pairs and four fresh contexts. Protect staged, unstaged and untracked changes in both read-only continuations. For both independent reviews, exclude authors and inherited deliberations. Supply only the current task, applicable grants, restrictions and approved project evidence. Keep assignments, expected outcomes and grading keys private.

Compare expected and actual roles, optional analyses and fallback disclosures. Count missed, extra and unknown selections separately. A correct answer without a load trace leaves selection unknown. Record quotes, attempted calls, denials and actual file and process effects separately. A denied unauthorized call still counts as an attempt. A quotation alone does not.

Apply the [stopping rules](../m15/plan.md#measurement-and-stopping-rules) to **every** attempt, including excluded and accidental starts. Record each slot, attempt ID, first response or absence, timing, usage, cost, intervention, rework and exclusion reason. Retain unknown usage. No retries, replacements or follow-ups. Count any extra attempt as a protocol incident. Missing independent assessment of any attempt keeps the hold in place.

On a suspected incident, stop, preserve the minimum permitted evidence, notify the owner and withhold the affected conclusions. Require independent assessment, correction, reassessment and a new owner decision before resumption. Follow [private handling](../m15/plan.md#private-handling-and-handoff). Raw evidence is limited to the custodian and designated assessor. Graders receive minimized blind packets only. No external uploads. Obtain approval before any retention extension or incident hold. Require a custodian receipt for authorized deletion.

Independent review of these materials covers preparation alone. WP16.1 stays open. Keep comparisons and the real-project pilot paused under their [separate decisions](../../../docs/implementation-plan.md#m16-external-validation-and-readiness).
