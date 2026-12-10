# M0 closed · M1-A authorized

**Latest checkpoint** — A4 blocked. The owner granted 12 included-only sessions with US$0 additional spend. All 12 remain unused. See the bounded qualification and continuation below.

On 2026-12-10 the owner said “Accept the proposed M1-A scope, close M0, and authorize implementation of M1-A only, subject to its documented boundaries, verification requirements and stop conditions.”

This decision supersedes pending wording in the historical records below. The foundation was already accepted. The accepted behavior and approach cover this slice only. G3 covers A1–A5 under the entire [assignment](m0-initial-scope.md), including conditional isolated trials and scoped local defaults. Stop at A5 or earlier for affected blockers. No subsequent package, feature acceptance, installation for real use, integration or publication follows. Treat authority mistakes as high consequence and require independent review.

Approved inputs at base 4d2819a, SHA-256 in order below. Preserve these snapshots. Supply the identical untracked G0 file separately at repository root for development review on another checkout.

- [G0](../PROJECT.md) `896ab72f2a17d654beaf3ecef15b559c295c421fa6f3f1f61e6babb58df73052`
- [Foundation](m0-foundation.md) `1bc4be7a32cdfe8ec6e9e42d0c7d8f18d95290759ec178c048d69914076f1535`
- [Assignment](m0-initial-scope.md) `d39a875ab1096fe24ad373730157c1bbbe3c089d82cb4e3b6d4a6735cd2046c6`

M1-A remains open pending evidence. See the [frozen cases](../software-engineering/evals/cases.md).

## Development evidence · 2026-12-10

Direct local checks on macOS, Python 3.13.7, Git 2.43.0. A1 frozen at df3d847. A2–A4 evidence applies to the workflow, playbook, package and scripts committed alongside this section. No external provider code or text bundled. The [foundation](m0-foundation.md) records design influences and license observations.

| Check | Status | Observation |
|---|---|---|
| A1 synthetic baseline | PASS | Generated base, native, stale, missing and conflict separately. `python3 -B -m unittest` passed one order characterization in each. Base HEAD 1d3d87252cba70c0c694d7bc2760ed3c4c81fb3c. Duplicate behavior remains proposed |
| A1 controls | PASS | `python3 software-engineering/evals/case.py test` detected a wrong revision and changed unstaged bytes |
| A2/A3 | NOT VERIFIED | [Route](../software-engineering/workflows/recovery.md), [playbook](../software-engineering/playbook/resume.md) and one self-contained candidate written. Usefulness needs trials |
| A4 structure | PASS | `python3 scripts/check_m1a.py` checks the fixed package layout, narrow frontmatter and inline local link format, reference equality and human page links |
| A4 mutations and filesystem restore | PASS | `python3 -B scripts/test_m1a.py`. Initially missing checker (import error only). First implemented run failed one of six because touching a case alias created no extra file here. Split actual rename and extra-file tests. Seven passed including backup, copied bytes and restore. No host discovery implied |
| I/E/T/D/X/N/M/C/R/H, both locales, plain/upstream/alone/mixed as applicable | BLOCKED | Zero trials attempted. No selection, catalog in isolation, reference loading, behavior, preservation during trials, comparative value, fresh handoff, interactive rollback or repeat evidence. Scores and costs unknown |
| A5 final package review | BLOCKED | Requires complete trial evidence and independent disposition on the resulting revision |

Codex CLI 0.165.0 help lists sandbox, JSON and ephemeral options (PATH alias warning). This session exposes the checkout, unrelated providers and service tools. No verified isolated trial host or permitted model cost/run ceiling established. Docker and Podman absent from PATH. CLI flags alone cannot show containment. Do not start trials here. Prefer an isolated disposable host with only the selected inputs, inspected discovery and permissions, controlled model access, denied other effects, private external capture and enforced budget. Otherwise defer trials and keep M1-A open. No real installation or remote action.

## Independent review and correction

A fresh read-only reviewer inspected 4d2819a..43f3efa, checked the inputs and repeated offline checks. **Changes required** on that candidate. High finding in evals/case.py reproduced command execution from a local diff helper during state capture. No trials used it. The correction retains df3d847 as the original expectation revision, with unchanged grading. Post-run capture now compares ordinary bytes and modes including Git internals on an isolated quiescent volume, rejects links and special files and invokes no Git. Inspect Git evidence before exposure. See the [operator sheet](../software-engineering/evals/trials.md). Both route copies warn about configured helpers. Regression uses a marker helper and requires absence of the marker. Low finding retained as a limitation. Link checks are lexical for the documented subset and cannot prove Markdown rendering or activation. The current entry has a prose link.

Additional direct observations include successful playbook copy, recursive diff and removal from disposable discovery, restored untracked intent setup and detection of an index change. These cover filesystem behavior only. Lesson for subsequent work — include evaluator actions in the isolation boundary, even when the intended operation only reads state.

## Earlier disposition · stop at the trial prerequisite

**M0 closed. M1-A authorized and incomplete.** Independent read-only re-review approved the offline candidate `90b5704c2d95b855c0a9615582ef719ad968617113df3776be6a1db6e39f815d` with the non-blocking lexical limitation above. This record follows that review. The reviewer confirmed the high finding resolved, repeated the helper probe without subprocess creation, detected altered configuration and index, and verified rejection of hard links, directory links and FIFO. Direct and independent reruns passed the structural checker, seven tests, harness controls, five order characterizations and scoped diff check. No material offline finding remains open.

A4 live evidence and final A5 disposition are **BLOCKED**. No owner usability judgment, compatibility claim, feature acceptance or release follows. Local commits only on main, index clear at handoff apart from recording this report, unchanged PROJECT.md intentionally untracked. No push. The next proposed assignment is to finish A4–A5 within the existing grant. Defer any follow-on scope proposal until trial findings are available.

### Trial prerequisite recheck · 2026-12-10

**BLOCKED before A4 live trials.** Direct local inspection at `6ce518a` matched all three approved hashes. G0 remained untracked. Only this record differed from `90b5704`. The frozen cases matched `df3d847`. No superseding grant was found. Local main was four commits ahead of its cached tracking ref with a clear index. No remote check. The structural checker, seven package tests, harness controls and scoped whitespace check passed again.

- **Budget unavailable.** No permitted host/model, hard ceiling, remaining allowance or enforcement evidence was supplied. No model probe, participant or reviewer was invoked for this recheck. Keep spending stopped. The owner needs to identify the permitted local model and allowance. Verify an independent limit that stops excess use, including setup, retries and handoffs.
- **Isolation unverified.** A non-model macOS probe used two disposable ordinary files with synthetic contents, an empty environment and `/bin/cat`. The nested sandbox refused to apply a deny-by-default profile (both exits 71). Outside nesting both reads aborted (signal 6), including the intended positive control. A separate allow-by-default diagnostic denying writes, network and reads of the withheld file returned the visible contents (exit 0) and denied the withheld read (exit 1). This demonstrates one file denial only. No participant used that profile. No verified disposable participant host was identified.
- **Required next evidence.** Identify an allowed local host under the no-installation and no-remote-operation limits. Demonstrate positive and negative controls under actual participant permissions, including restricted discovery, inaccessible source, answers and secrets, read-only fixture, controlled model access, blocked unrelated effects, fresh state and private operator capture. Follow the operator sheet before spending any run.

For each frozen case in both languages and each applicable arm there were zero attempts and zero graded outcomes. Rates, comparative value and live preservation are unknown. No live rollback, fresh handoff or final independent disposition exists. The earlier offline review covers its named candidate only. Keep M1-A open. Resume A4 only after both prerequisites are evidenced, then review the resulting revision and evidence at A5 and stop.

## Owner checkpoint · bounded qualification · 2026-12-10

This decision supersedes the missing allowance above and narrows the next checkpoint. M0 stays closed. M1-A stops early at A4. The owner permits the existing Mac, disposable local qualification and only approved Codex inference on synthetic M1-A inputs as an exception to the remote prohibition. Keep authentication outside participant reach. Seek specific approval before installation, administrative access, persistent configuration or paid infrastructure. Preserve normal configuration, real projects and G0. No real installation, remote Git, external agents, integration, publication or later package.

**Ceiling granted, live enforcement BLOCKED.** Included entitlement only, US$0 additional spend. Count every initiated participant session including setup, discovery, failures, retries and handoffs. Reserve before launch. No automatic expansion. Pause for owner review at 12 or earlier on blockers. Used **0/12**, remaining **12**, currently executable **0**. No inference or account network query for qualification. Additional trial spend US$0. Available included capacity unknown.

Direct local inspection at `a260cfa` matched all three hashes. Only this record differed from reviewed `90b5704`. Frozen cases matched `df3d847`. The following are operator diagnostics, with no participant, model or real service as a test target.

| Check | Observation | Limit |
|---|---|---|
| Host and access | macOS 26.7.3, process reports x86_64, Codex CLI 0.165.0, ChatGPT login, locally configured gpt-6.2-astra, xhigh, default tier. PATH alias warning. No checked local VM/container launcher found on PATH | Proposed matched settings only. Model availability and included quota unknown |
| Billing | Local exec help and generated app-server schema inspected offline. GetAccountRateLimitsResponse exposes nullable ordinaryUsageAllowed and credit information. No included-only enforcement established. An API key variable is present in the operator environment. Never inherit it | A snapshot cannot prevent subsequent credit consumption or fallback. No verified credential-separated transport, hard per-session request/time limit or nested invocation denial |
| Session accounting simulation | In a disposable private directory, 24 independent Python processes, up to eight concurrent, attempted atomic mkdir of slots 1 through 12 in order, skipping existing slots. Exactly 12 unique reservations and 12 refusals. Slot 1 exited with a simulated failure after reservation. A further fresh process refused. No refunds | Demonstrates counting only. No live launch path connected. A sole controller must protect one persistent ledger across restarts, refuse missing or ambiguous state and prevent bypass |
| Restricted macOS profiles | Empty child environment, temporary synthetic fixture and withheld sibling, local listener owned by operator. Four profiles tried narrow system read allowances with and without expanded runtime paths, each under default denial or explicit data-read/write/network/exec restrictions. In all four, permitted and withheld cat, touch and nc aborted with signal 6. Unlisted echo execution denied. Unsandboxed listener controls succeeded | Failed positive read 4/4. Aborts provide no evidence of effective isolation |
| Diagnostic profile | Allow by default, deny reads of withheld sibling, writes, network and execution except cat/touch/nc. Visible read succeeded. Withheld read, fixture creation, unlisted echo and connection to the reachable private loopback listener were denied | Specific controls only. Other reads remain possible. Never use for participants |

**Isolation BLOCKED.** No qualified participant environment. Source, answers, private home, other projects, credentials, prior sessions and operator evidence must be inaccessible under the actual runtime. Demonstrate fresh discovery and tool inventories, read-only mounts, restricted transport, denied unrelated effects and protected independent logs. Repeat controls there. A successful utility probe cannot qualify Codex.

**Results.** For every applicable frozen case, language and arm, zero attempts and zero grades. Rates undefined. Copied discovery, overlap, negatives, recovery, preservation, interactive rollback and handoff remain blocked. No comparative or compatibility claim. No new independent review. Keep earlier failures and offline review scoped to their revisions. Lesson — test permitted reads alongside denials and enforce spending independently of session counts.

**Owner decision.** Keep the cap. First establish whether the account can fail closed on included allowance exhaustion. Request sanitized provider-side evidence or narrowly authorize read-only inspection of relevant account controls and official documentation. Do not send credentials. If unavailable, defer. A VM alone cannot fix billing. If billing is feasible and local profiles remain insufficient, return a separately costed disposable VM proposal before installing anything. Prefer a clean guest without shared home, clipboard, host services or direct egress, operator-owned evidence and a separately verified authenticated inference channel.

**Planning estimate only.** Eight shared cases (I/T/D/X/N/M/C/R) × two languages × four arms give 64 initial cells assuming all applicable. E adds four Xavier cells. Up to 12 H sessions follow successful I/E parents. Plan for up to 80 initial behavioral sessions plus discovery, rollback, retries and repeats. Dependencies can block cells. Two extra repetitions of X/M/C across all arms and languages alone add 48, with further routing, handoff, correction and review work contingent on findings. No measured cost per session. Keep additional spending at zero. Decide expansion only at owner review using actual usage and gaps.

### Fresh-session continuation

> Resume M1-A only at the bounded checkpoint above. Recheck inputs, instructions, local changes and remaining allowance. Preserve untracked PROJECT.md. Resolve included-only enforcement and participant isolation before any trial. Follow the frozen cases and operator sheet. If qualified, prioritize copied discovery, eight matched bilingual I cells, four Xavier E cells and an H when feasible. Count probes against the same 12, report displaced cells and pause at the owner checkpoint or earlier blocker. No automatic expansion. Full evaluation, corrections, rechecks and independent review of actual revision and evidence remain required before A5 disposition. Stop at A5.
