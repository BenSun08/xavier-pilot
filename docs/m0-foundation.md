# M0 technical foundation

**Accepted by the owner on 10 December 2026.** The owner stated “accept the proposed technical foundation”. This establishes the technical direction under [PROJECT.md](../PROJECT.md). Retain Spec Kit as the baseline and the six MVP candidates. Compatibility claims, experiments and deferred decisions retain their recorded evidence status.

The decision applies to the proposal reproduced below, including its original review wording (SHA-256 `9cf933571fa9bd45567f00f5febde2a7da230d8a10c0ca4b068255dd68677f2d`, starting at the original title). The [bounded M1-A scope](m0-initial-scope.md) still needs owner acceptance for M0 exit. G3 implementation authority remains pending.

---

# M0 technical foundation for owner review

10 December 2026 · Investigation and proposal only · [First assignment and evaluation plan](m0-initial-scope.md)

[PROJECT.md](../PROJECT.md) §§7–20 governs. G0 stands. This assignment covers investigation and planning. M0 exit, G1/G2 decisions where applicable, G3 execution, later milestones and G5 operations remain separate. Nothing here changes the definition or grants authority.

**Recommendation.** Keep native project records, prefer Spec Kit for substantial new work, and attach delegation to identifiable tasks. Use Codex to coordinate one compatible procedure at a time. Start with one independently copied navigator that can recover a familiar project and produce a bounded prompt. Test the authority boundary before giving it execution responsibilities. Keep all six candidates and the full §17 release bar.

## Evidence and limits

**Observed** means a local command or file was inspected. **Documented** describes upstream claims at inspection time. All designs and future tests below are **proposed**. Missing runtime evidence stays **unverified**. Moving documentation can differ from installed versions.

At inspection HEAD was `4d2819a` with only LICENSE tracked. Approved PROJECT.md was present and untracked, SHA-256 `896ab72f2a17d654beaf3ecef15b559c295c421fa6f3f1f61e6babb58df73052`. Use that identity until a tracked revision exists. Include the approved bytes in a future reproducible development baseline only within scope. No Spec Kit project, Xavier implementation or evaluation baseline existed here. A clean clone of that HEAD lacks the definition.

## O01 · Spec Kit boundary

**Observed locally.** `specify version --features --json` returned 1.0.9 with bundled templates. Python distribution metadata requires Python ≥3.11 for this CLI. The following paths are relative to installed `specify_cli/`. Inspect the project's actual generated copies as well. CLI upgrades and a project's installed scripts can diverge.

- `integrations/codex/__init__.py` targets `.agents/skills/speckit-<name>/SKILL.md`. Discover actual generated names and configuration before suggesting an invocation. CLI presence alone establishes neither project initialization nor host discovery.
- In `core_pack/scripts/bash/common.sh` (SHA-256 `ff7ab71ddcf3db2ee85564a3fd66b4d2a26390150a8540c62109541e5ae607a0`, lines 27–228), validated SPECIFY_INIT_DIR wins, then ancestor .specify discovery, then script-relative fallback. SPECIFY_FEATURE_DIRECTORY wins over .specify/feature.json → feature_directory. Relative values join the project root. SPECIFY_FEATURE labels the result. Branch names and numerical prefixes are unsafe selectors.
- `check-prerequisites.sh` lines 100–110 has a non-persisting paths-only branch without prerequisite validation. The Python counterpart also passes a no-persist argument in this mode (source inspection only).
- Bash template content resolution (common.sh lines 617 onward) considers project overrides, priority-ordered presets, extensions and core. Layers can compose. `setup-tasks.sh` requires plan.md and spec.md and exposes the effective content. `core_pack/commands/tasks.md` prefers TASKS_TEMPLATE_CONTENT, falls back to the template path for older scripts, and instructs generation of a strict sequential checklist with optional parallel and story markers. A selected filename alone can miss customization.
- `core_pack/commands/implement.md` covers the whole task list, can dispatch hooks, considers parallel tasks and instructs the agent to mark completed items [X]. This is prompt behavior by design. No transactional, package-limited update guarantee was established.

**Reproducible probes.** Ran installed Bash helpers with jq in temporary non-Git directories. Set SPECIFY_INIT_DIR to a scratch root containing .specify. Use the installed `core_pack/scripts/bash/` scripts. Each observation below concerns the indicated files only.

| Inputs and invocation | Observed result |
|---|---|
| Only SPECIFY_FEATURE=123-name, no selector file. Run check-prerequisites.sh --paths-only --json | Exit 1, missing directory selection |
| Set feature_directory to an existing relative directory named `custom one`. Repeat without label, even with no feature documents | Returned that directory and conventional spec.md, plan.md, tasks.md paths |
| Also set SPECIFY_FEATURE_DIRECTORY=other. Repeat paths-only | Returned other. Selector file still named custom one |
| Same override, run --json --require-tasks without paths-only, no plan | Exit 1 for missing plan. Selector **changed to other** |
| Add other/spec.md, plan.md, sentinel tasks.md. Give core and .specify/templates/overrides/tasks-template.md distinct text. Run setup-tasks.sh --json | Returned override path and CUSTOM content. Sentinel survived setup. Generation by an agent was not exercised |
| Fresh root, existing sibling, directory override ../sibling, SPECIFY_FEATURE_NO_PERSIST=1 | Paths-only returned the outside path. Ordinary --json failed for missing plan and still wrote the selector |

[Upstream environment reference](https://github.github.com/spec-kit/env-vars.html) documents that last flag. No match in this installed core pack. Treat documentation as version-sensitive. See also [core behavior](https://github.github.com/spec-kit/overview/core.html) and [upstream project](https://github.com/github/spec-kit). The installed files anchor these findings. No equivalence to a remote tag is assumed.

**Proposed integration contract**

1. Identify the requested objective, actual root/worktree, local instructions, generated integration, versions, selectors and optional hooks. Prefer reading files. Only use inspected compatible paths-only helpers when permitted. Resolve real paths including symlinks, check scope and file existence, and reconcile competing signals against intent. Stop affected work on ambiguity, unauthorized external paths or missing mandatory evidence. Never initialize, switch features, repair, regenerate or execute hooks during discovery.
2. Read effective spec, plan, tasks, constitution and relevant local customizations. Preserve native identifiers and extensions. Use installed specify/clarify/plan/tasks procedures selectively when their writes and side effects are authorized. Keep delegation outside generated files. Avoid overriding upstream templates, building an extension or invoking broad implement for a single package. A mandatory incompatible hook blocks that route.
3. With adequate alternative records, bind the same responsibilities to native sections or issue revisions. For a small change use a short scoped record. If Spec Kit is missing, stale or incompatible, disclose the mapping and limits. Request a prerequisite only when required intent, authority or evidence cannot be established. No migration by default.
4. Before any status write, re-read the approved mapping and current bytes. Require a unique matching task, verified task outcome and permission. Apply a narrow contextual checkbox change using native syntax, preserving order, labels, surrounding bytes and unrelated edits. Compare the diff, re-read and cite evidence. On concurrent change, conflict, unsupported layout or write failure, leave status pending and report reconciliation needed. Never regenerate to check off work. Distinguish task completion, package review, feature acceptance and delivery.

**Qualification before M2 writes.** Reproduce on a pinned initialized Codex project in isolation. Exercise default and customized templates through generated commands, hooks disabled and conflicting, missing/malformed selectors, nested roots, alternate worktrees, outside paths, mixed checked states, duplicate IDs, regeneration, custom formatting and intervening edits. Compare selector, index and file bytes before/after. Only the intended status may change on success. Ambiguous updates must abstain. Record actual helper hashes, host and OS. Qualify other versions and PowerShell separately or declare limits. No version is yet endorsed end to end.

## O02 · Spec Kitty decision

**Documented.** Compared [Spec Kitty CLI 3.2.7 on PyPI](https://pypi.org/project/spec-kitty-cli/3.2.7/) ([publishing revision](https://github.com/spec-kitty/spec-kitty/tree/fb4e8fa9810d053e31d94e9ccc71259b4946c7db)), the [status model](https://docs.spec-kitty.ai/architecture/status-model.html) and [upstream README](https://github.com/spec-kitty/spec-kitty). Moving docs include a 4.x candidate line. Do not project its features onto 3.2.7. The GitHub release API returned HTTP 403, so no latest-release claim is needed. spec-kitty was absent from PATH. No installation, migration, comparative timing or live Codex trial was performed.

| Criterion | Spec Kit plus thin references | Spec Kitty implications |
|---|---|---|
| Human authority | Record exact owner decisions near scope. Enforce through procedure and checks | Review, acceptance and merge transitions help, but lane changes alone cannot establish G3, G4, G5 or comprehension |
| Verifiable boundaries | Task links, exclusions, dependency evidence and scoped diffs require deliberate checks | First-class package files, lifecycle and isolated work strengthen separation. Still verify actual changes and authority |
| Single source | Native tasks own completion. Companion owns delegation | Mission files and canonical status event log with derived snapshot can work if adopted as authority. Mirroring both invites divergence |
| Incremental adoption | Works with an existing issue or one small change | Initialization and mission conventions add conversion cost to existing records |
| Recovery | Reconcile records, revisions, tests and pending decisions manually | Transition history and next-action tooling aid interrupted or concurrent work. Verify projections and evidence |
| Codex usability | Installed integration source known. Narrow procedures still need trials | Codex advertised. Runtime-selected next actions need gate and stop testing |
| Installation and upkeep | Optional CLI, Markdown and small local checks. Track helper drift | Separate CLI, generated integration, configuration, upgrades and status compatibility |
| Git assumptions | Ordinary checkout works. Worktrees optional under authority | Documented isolation and merge flow benefit parallel Git work, with extra branch, conflict and cleanup concerns |
| Human evidence | Small readable mapping and links. History quality depends on discipline | Readable package briefs plus machine transitions. Reconstruction may require status tools and underlying evidence |

**Decision proposed before package management work.** Retain Spec Kit. The strongest Kitty benefit is concurrent coordination and resumable transitions. No demonstrated advantage yet offsets adoption cost for a single owner delegating bounded changes. Borrow explicit dependencies, review return reasons, visible next action and revision-linked transition history. Avoid a second ledger, scheduler or dashboard. For an existing Kitty project respect its native authority.

Reopen before adding substantial tracking logic if recovery or concurrency proves costly. Run the same interrupted two-package case on pinned alternatives, with one revoked grant, changed tasks, rejected review and withheld merge. Require preserved state, independent evidence and no unauthorized effects. Compare setup, duplicate edits, interventions and reconstruction effort. Require material practical advantage and owner approval to switch.

## O03 · Capability reuse

**Observed inventory.** The session advertises the named installed families below. Inspected representative SKILL.md files and package metadata. These are candidates for the indicated modes. No provider was behaviorally certified. One primary procedure per activity. Read selected guidance when whole-provider defaults conflict. Never transfer authority through a provider.

| Source and local evidence | Proposed use and constraint | Fallback |
|---|---|---|
| [Matt Pocock](https://github.com/mattpocock/skills) 1.3.2, package.json, grilling, domain-modeling, code-review | Invoke grilling for unresolved decisions when appropriate. Consult modeling/design selectively because glossary or ADR writes may follow. Review expects a fixed base and parallel fresh agents | Focused interview and existing records. One neutral fresh reviewer where required |
| [Superpowers](https://github.com/obra/superpowers) 7.0.1, plugin metadata, TDD, systematic-debugging, executing-plans | Prefer compatible TDD and diagnosis directly. Whole-plan continuation and branch-end review can exceed package scope or miss earlier review | Project red/green and evidence-led debugging, explicit package stops |
| [Addy Osmani](https://github.com/addyosmani/agent-skills) 0.6.19, plugin.json, planning-and-task-breakdown, incremental-implementation, evals and sync | Consult decomposition, quality, interfaces, source checks, security, Git and delivery as needed. Avoid duplicate plans, competing coordinators and automatic delivery. Learn from checks below | Existing tasks and project checks, explicit destination verification |
| Understand Anything, local understand entry and JS resources, revision unknown | Optional mapping after checking runtime, graph writes (.ua or legacy location), delegation and exposure | Read source, callers and tests directly. Use portable diagrams |
| Project tests, browser and platform tools | Verify prerequisites per environment. Consider [Trail of Bits](https://github.com/trailofbits/skills) for justified specialist security review. External candidate only | Preserve missing platform, specialist or live evidence as blocked when mandatory |
| Spec Kit and Kitty above | Select native planning only within authorized effects. Kitty is design input | Existing project records |

Maintain dated capability entries with purpose, actual invocation, source/version, prerequisites, reads/writes/network/delegation, conflicts, substitute, scope tested and evidence. On demand distinguish file presence, host listing, configuration, runtime smoke and scenario compatibility. If missing, use an equivalent and disclose it, continue independent work with gaps, or stop mandatory work. No blanket plugin dependencies. No other host certification.

**Why retain the six candidates for evaluation** (hypotheses). Compare engineering against ordinary prompting and native planning for correct transitions and less repeated setup. Compare readiness against interviewing and constraint guidance for proportionate prerequisite decisions. Compare implement-work-package against native implementation and incremental practices for authority and recovery. Compare onboarding against mapping for scoped confidence dispositions, walkthrough against explanation for owner teach-back, and feature-verification against review for combined evidence and remaining human decisions. Measure before changing the inventory. Keep planning, independent review, recovery, environment assessment, delivery and retrospectives as procedures.

## O05–O06 · Durable delegation and review proposal for M2–M3

Use §12 ownership. Native intent, plan and tasks remain authoritative. A companion work-packages.md or equivalent groups references and carries the grant and package disposition. Link evidence once. Navigation summaries carry freshness and pointers. Resume from current instructions, request, Git including staged and untracked work, records and actual outcomes. Resolve contradictions before relying on summaries.

Record decision, owner, time, gate, proposed/approved/superseded/revoked state, package or explicit batch/feature, conditions, expiry if any, exclusions, operations and stop rules. Bind task locators to an inspectable approved revision or immutable content snapshot including intent, checks and dependencies. A digest detects change but cannot recover meaning. Preserve the old reference and record reconciliation.

| Difference on resume | Disposition |
|---|---|
| Only checkboxes, editorial text or uniquely mapped renumbering | Verify evidence or equivalence, document mapping and continue within surviving grant |
| Same T003 now targets another behavior, split/merged scope unclear, weaker tests, new dependency/risk, missing baseline or revocation | Suspend affected work, show delta, request the applicable decision. Leave unrelated authorized scope available |
| New task or parallel opportunity | Exclude unless covered. Parallel implementation needs plan authority. A [P] marker confers none |

Apply §10 independently to package and feature. Verify targeted behavior before scoped local commit when applicable. Preserve staged user changes. For required review give a fresh read-only context a neutral brief, base and exact candidate, criteria, risks, callers and isolated checks. Require independent inspection, evidence, severity, uncertainties, scope and disposition. Record context provenance. Reject recycled summaries or a changed revision as sufficient review. Fix, reverify, commit scoped corrections and obtain required re-review of the new revision. Without a reviewer prepare a fresh-session prompt and keep review blocked. Reconcile combined behavior separately. Track comprehension and owner decisions independently. Test with planted defects, misleading summaries, missing reviewer and a post-review regression.

## O07 · Packaging and maintenance recommendation

Follow the [Agent Skills specification](https://agentskills.io/specification) and [Codex discovery documentation](https://developers.openai.com/codex/skills). Keep portable name and description, directory match, concise instructions, explicit inputs and stops, progressive local references and optional version metadata. Separate host hints from portable behavior. Codex documents repository ancestor scanning and user discovery. Same-name copies may both appear. Detect ambiguity before testing or upgrading.

- Keep development decisions in docs and later feature plans in specs when useful. Domain workflows own transitions, references own shared policy, the playbook teaches by objective, and skills direct use. Keep single-consumer detail local. Link human guidance to authoritative sources. Distribute necessary shared copies inside each skill. No runtime parent paths, required siblings, implicit repository checkout or network fetch.
- Copy a complete directory from a known revision into the user skill root (~/.agents/skills/) or an isolated project .agents/skills/. For the collection repeat for the six directories at one release. Recommended environment adds individually verified optional providers. Development symlinks are optional after testing. Document other installers only after verification.
- Inventory collisions and local edits. Back up outside discovery, compare contents, replace only selected Xavier directories explicitly, recheck discovery and behavior in a fresh session. Roll back by restoring exact previous copies and retesting. Preserve other providers. Record one repository SemVer, revision and compatibility notes including breaking 0.x changes. Track provider versions separately.
- Test one copied skill with source and siblings inaccessible, then collection, mixed providers, duplicate names, update and rollback. Verify actual discovery, resources, action and fallback. A valid tree alone cannot establish usability.

**Synchronization evidence.** Inspected Addy 0.6.19 scripts/sync-shared-references.js (SHA-256 `038e717d2641cecd002735f948ea4c3c41ce7650d6d067c5568631c1f83c66e2`) and ran its Node --check against its installed tree. It reported 20 matching copies. It infers simple Markdown names from entry and immediate reference files after stripping fences, imports a lint helper, compares bytes and flags unused copies. Missing source names can be skipped during enumeration. Write mode removes managed directories before copying. Its fixed roots, implicit selection and deletion semantics would need adaptation.

**Choice.** Borrow the design only. Start with explicit source-to-destination pairs and byte checks, even if copying manually. At real sharing, use a small original Python standard-library check over a sorted repository-only mapping, plus explicit refresh when justified. This costs a maintained mapping but handles workflow and reference roots without Node, regex inference or inferred deletion. Use stable relative paths and consistent LF checkout policy. Check transitive local links inside each isolated package.

Check mode writes nothing. Fail on missing source or copy, drift, extra managed files, duplicate/case-colliding destinations, traversal, symlinks or broken links. Report deterministic paths. Refresh validates all inputs first, shows changes, writes only declared generated targets, protects unexpected edits and reports obsolete files for scoped resolution. Never recursively clear directories. Require clean second run and negative mutation tests. Defer generalized tooling until the second consumer warrants it.

**Attribution.** Original work remains Apache-2.0. Keep providers external. Local licenses inspected for GitHub Spec Kit, Addy, Matt and Jesse Vincent's Superpowers are MIT. Kitty upstream identifies MIT. Trail of Bits repository indicates CC BY-SA 4.0, so check individual terms before reuse. Understand Anything redistribution terms remain unverified. Record author, URL, pinned revision, license, purpose, reuse mode and modifications in acknowledgements. For substantial MIT copies or adaptations retain copyright and permission text with every distributed copy. Check other notices, assets and compatibility separately. Hold uncertain redistribution. No upstream code or skill text is proposed for vendoring.

See the [evaluation, decision register and proposed first work package](m0-initial-scope.md).
