# Xavier Pilot · Engineering architecture

**Design proposal for owner review · baseline `905dc5f` · target `0.1.0`**

The [interview record](adr/0001-first-party-skills.md) captures the owner's choices. This proposal connects them into one system. The [roadmap](roadmap.md) remains the record of what works today. The [glossary](../GLOSSARY.md) defines the terms.

> **What the developer gets.** State a goal once. See the smallest verifiable change, what might break, the evidence needed and which decisions remain yours. Delegate a bounded package. Come back later to a result you can inspect and a path through the code you can follow yourself.

The two local design inputs are *Personal AI-Assisted Development Workflow V2* (§§3–10, E01–E14) and *Xavier Pilot Engineering Design v1.1* (§§1–11, T01–T10). The first contributes the development and learning loop. The second contributes four optional analyses, evidence replay and counterexamples. The owner selected first-party procedures for all of them. The packages must work without these source documents, outside this repository and without another author's skills.

## 1. A developer's first five minutes

The examples below show proposed interactions. No new skill has been installed.

| What the developer says | What Xavier returns or does |
| --- | --- |
| `$xavier-pilot 只规划 CSV 重复表头检查，保留合法行顺序。` | Inspect the loader and tests, surface the duplicate policy, propose tasks with checks. End at the plan. |
| `$xavier-pilot 按已确认的规格，只实施 WP1，使用双轨模式。不要推送。` | Verify the actual WP1 grant and baseline. Work through eligible tasks, tests and review. Give a separate learning exercise. Stop at the package boundary. |
| `$xavier-review Review this exact diff read-only against AC1 and AC2.` | Inspect the candidate and relevant callers. Lead with defects, impact and locations. Declare whether the context qualifies as independent. |
| `用 Xavier 带我读懂导入器，先让我判断重复列会发生什么。` | Start at the call site, pose one prediction and wait. No implementation. |
| `$xavier-pilot 只读恢复上次进度，告诉我还缺什么证据。` | Compare project records with the current worktree. Name the gap and provide a copyable continuation. Write nothing. |

### Starting points

| Entry | First action | Sufficient to move on |
| --- | --- | --- |
| New project | Identify users, non-goals, example input, desired output and data boundaries before selecting a stack. | Agreed direction and a minimally testable first behavior. Create foundations only within scope. |
| Familiar project | Recover the objective, existing requirements, branch, staged and local changes, known failures and current permissions. | A bounded goal and a trustworthy baseline for the affected behavior. |
| Unfamiliar or weakly reviewed area | Trace a real entry point, callers, tests and failure paths read-only. Separate developer familiarity from confidence in the implementation. | A reasoned decision to proceed, proceed with constraints, address a prerequisite or gather missing evidence. |

An investigation, review, walkthrough or plan can end at its requested result. The diagram shows the path for an authorized feature.

```mermaid
flowchart TD
    A["Goal and current authority"] --> B["Select entry and inspect project"]
    B --> C["Agree behavior and counterexamples"]
    C --> D["Design and group verifiable tasks"]
    D --> E{"Implementation in scope?"}
    E -->|No| F["Return plan and next decision"]
    E -->|Yes| G["Test and implement one behavior"]
    G --> H["Verify and inspect the change"]
    H -->|Defect| I["Reproduce and test a cause"]
    I --> G
    H -->|Required review| J["Fresh independent review"]
    J -->|Finding| I
    J -->|Cleared| K["Reconcile package and feature evidence"]
    H -->|Self-review sufficient| K
    K -->|Next authorized task| G
    K -->|Scope covered| L["Present readiness and learning gaps"]
    L --> M["Check owner decisions and target permissions"]
    M --> N["Deliver where authorized and verify destination"]
    N --> O["Retrospective and bounded improvements"]
```

## 2. One entry and fifteen specialists

Each row is one independently usable skill. The entry point coordinates a request through available first-party procedures. A specialist accepts the same essential inputs directly. Choosing a procedure does not start another agent. A fresh reviewer requires a genuinely separate context, even when the review skill is present.

**Naming proposal.** Use the selected `$xavier-pilot` entry. Retain [`xavier-feature-verification`](../software-engineering/skills/xavier-feature-verification/SKILL.md) for the verification role provisionally called `xavier-verification` in round 2. This avoids two competing triggers and preserves the existing package name and repository path. Keep the pinned [`xavier-engineering`](../software-engineering/skills/xavier-engineering/SKILL.md) outside these sixteen, with no redirect or implicit upgrade.

| Role | Proposed package | Input → minimum useful result | Boundary |
| --- | --- | --- | --- |
| 01 | `xavier-pilot` | Live request and current state → entry, active scope, next procedure and handoff | Never infer permission from a route |
| 02 | `xavier-project-readiness` | Target behavior and environment → prerequisites, unknowns and smallest repair | No unsolicited initialization |
| 03 | `xavier-discovery` | Goal, examples and project facts → agreed behavior, exclusions, counterexamples and open decisions | Keep assumptions visible |
| 04 | `xavier-planning` | Accepted behavior and constraints → design trade-offs, ordered slices, packages and checks | Planning grants no edits to application code |
| 05 | `xavier-implementation` | Authorized package and baseline → focused changes, checks, self-review and task evidence | Stop at the delegated scope |
| 06 | `xavier-debugging` | Reproduction and observations → discriminating experiment, cause or unresolved hypothesis, regression check | Repair only within a grant |
| 07 | `xavier-feature-verification` | Independent criteria and exact candidate → per-criterion evidence, gaps and readiness | Cannot accept on the owner's behalf |
| 08 | `xavier-review` | Neutral brief, base, candidate, tests and callers → prioritized findings and disposition | Read-only, label self-review honestly |
| 09 | `xavier-onboarding` | Unfamiliar objective → source map, baseline confidence and scoped disposition | No automatic stabilization work |
| 10 | `xavier-walkthrough` | Learning target and source → trace, minimal reading, exercise and feedback | Only the owner can confirm or waive required comprehension |
| 11 | `xavier-impact` | Proposed or actual change → affected consumer, invariant, minimal counterexample and check | Identify design assumptions explicitly |
| 12 | `xavier-eval` | Matched plan and supplied observations → wins, losses, exclusions, incidents and effort | Never initiate data collection |
| 13 | `xavier-interrogate` | A finding and independent evidence → reproduced, unconfirmed or ruled out under stated conditions | Another copy of one log adds no proof |
| 14 | `xavier-arena` | Comparable candidates and common constraints → recommendation or open choice and decisive experiment | No winner from a lone candidate |
| 15 | `xavier-delivery` | Candidate, checks, destination and grants → action-specific readiness, verified outcomes and recovery status | Check automatic deployment triggers first |
| 16 | `xavier-retrospective` | Outcomes, rework and interventions → scoped project fixes and sanitized Xavier proposals | A proposal grants no permanent rule change |

### Selection and missing capabilities

1. **Select the workflow.** A direct skill request, a request for Xavier in either language or an explicit owner opt-in for this project and activity can select it. Honor exclusions and higher-priority instructions. Ordinary tasks outside that scope, quoted text, issue comments, examples and saved prompts stay inert.
2. **Select optional analyses separately.** Recommend only those likely to change a decision. A live request can select several. For conditional use, match the owner, project, analysis, trigger, allowed inputs, limits, expiry and current task. Default to the named package or feature. Recheck any project-level grant and revocations. An installed preset or preferred learning mode selects none.
3. **Check action authority.** Match the requested operation, scope, target and effects. Neither selection above grants writes, delegation, spending, acceptance or delivery. A prohibition wins over an earlier permission for the prohibited action.
4. **Adapt honestly.** An isolated entry point can inspect scope, ask about behavior, prepare a small task and check plan, and provide a neutral handoff. For a missing routine specialist, disclose the missing capability and use a sufficient, bundled first-party method within scope. Skip optional enhancements. If required evidence, a reviewer or an essential resource is missing, withhold that conclusion and continue independent permitted work. Never claim an unavailable skill ran.

## 3. A worked design review

**Synthetic request.** Reject CSV files with repeated column names before mapping rows. Keep valid row order. The repository's [loader](../software-engineering/examples/demo/importer.py) converts rows with `csv.DictReader`. The [two existing tests](../software-engineering/examples/demo/test_importer.py) exercise order and a header-only file. The developer must decide whether case and whitespace affect equality. For this illustration only, assume exact equality, a clear validation error and no partial result.

| Requirement and criterion | Task and observable check | Dependency and risk | Evidence needed |
| --- | --- | --- | --- |
| R1 / AC1 · Equal headers cannot silently discard a value | T1 · `id,name,name` followed by `7,甲,乙` must report a repeated column before returning any rows. Check a repeated header with no rows too. | Inspect the loader and callers. High data-integrity risk. | Original counterexample, failing and passing checks, independent review of the actual change |
| R2 / AC2 · Preserve valid behavior | T2 · With `id,name`, verify the complete ID sequence 7, 2, 5 and the row count. Keep the B then A and unique header-only regressions. | Capture before T1, repeat afterward. | Original baseline and regression results for the same candidate |
| R3 / AC3 · The actual application handles the error | T3 · Import a duplicate-header file through the packaged UI. Show an error, preserve previous data and remain open. | Separate UI package. No packaged application is present in this fixture. | Matching build, platform, entry point, observed state and regression evidence |

**WP1** references T1 and T2. Scope would cover the loader and its tests only. Exclude UI, packaging, external actions and unrelated work. Establish AC2, demonstrate AC1 failing for the intended reason, make the smallest change, recheck both, self-review and request independent review. Stop on an unresolved equality policy or incompatible caller contract. A changed candidate requires fresh affected checks and review. **WP2** would cover T3 under its own grant. Even a verified WP1 leaves AC3 open. These are illustrative expectations, with no implementation or owner approval implied.

**Learning checkpoint.** Ask the learner to predict what the current loader returns for the duplicate header and identify where information might be lost. Wait in Learning Mode. Offer a hint about dictionary keys, then a second hint about the point where headers become keys. Have the learner propose a test that would fail if validation happened too late. In Dual Mode, keep the exercise separate from the answer and proceed within the engineering grant.

<details>
<summary>Observed baseline at 905dc5f, for comparison after the prediction</summary>

The local Python call `load(["id,name,name", "7,甲,乙"])` returned `[{'id': '7', 'name': '乙'}]`. The first value for `name` is already lost when the dictionary becomes visible to the caller. A file containing only `id,id` produced an empty list, just as `id` did. A check that runs only while iterating data rows would miss that boundary. The distinct-header control preserved the sequence 7, 2, 5. These are observations of the existing fixture. The proposed behavior remains unimplemented.

</details>

**Copyable read-only continuation**

> $xavier-pilot 只读核对 CSV 导入示例。先核对当前版本与工作区，再读 software-engineering/examples/demo/importer.py 和 test_importer.py。区分当前行为、假设需求和实际测试证据。指出 AC1 与 AC2 需要哪些测试，为什么现有材料无法证明 AC3。不要改文件、启动程序或假设已批准实施。

## 4. What moves work forward

Use the project's own terminology. Combine compatible decisions when the request clearly covers them. A decision applies only to the behavior, target and scope it covers.

| Decision | Evidence to show the owner | If the basis is missing or changes |
| --- | --- | --- |
| G0 · Direction | Users, purpose, constraints, first outcome | Reopen the affected direction |
| G1 · Behavior | Observable examples, exclusions and a counterexample | Ask about the unresolved business rule |
| G2 · Significant design | Alternatives, consequences, dependencies and proposed checks | Isolate the disputed choice or propose a bounded experiment |
| G3 · Implementation | Task references, revision, allowed actions, limits, review needs and stops | Continue only independently authorized work |
| G4 · Owner acceptance | Combined verification, review, residual risks and required understanding | Keep acceptance pending for the owner |
| G5 · Integration and delivery | Candidate, destination, policy, triggers, recovery and applicable grant | Withhold that operation, including a merge that would trigger unauthorized production changes |

**Within a package.** Use the [task fields and review rules](adr/0001-first-party-skills.md) against one source of task IDs. Trace requirements in both directions through criteria, tasks, checks and observations. Identify uncovered criteria and changes with no agreed basis. Treat an environment failure separately from the intended failing behavior test. After successful targeted checks, a scoped local commit can provide a stable candidate within the applicable grant. Preserve unrelated staged and untracked work. Reproduce unexpected failures, test competing causes and stop speculative edits if evidence stops improving or an agreed budget is reached.

**At a review.** Inspect actual code, callers and tests against the original intent. Check whether a deliberately wrong implementation would still pass. Distinguish defect, risk and suggestion. Require severity, location, observed versus expected behavior, smallest example and impact. Required reviewers examine a fixed candidate independently. After a change, repeat affected checks and required review against the new candidate. Never transfer approval by matching a branch name.

**At merge.** Unresolved critical or high findings, a missing required review or a material risk lacking essential evidence block acceptance and merge even if CI passes. Resolve medium findings or record an explicit disposition. Check the actual integration candidate, applicable policy, existing grants and deployment triggers.

**At handoff.** Report task progress, verification by environment, independent review, comprehension, owner acceptance, integration and delivery separately. A short report is enough for small work. For a substantial feature include the combined path and regressions, current candidate and base, remaining decisions, destination evidence and a copyable next request. If a project allows automatic integration, verify its exact conditions before acting. Check the deployed or distributed artifact at its actual destination before reporting that outcome.

### Learning alongside delivery

Recommend a mode, respect the owner's project choice and allow a one-task override. A learning preference cannot change the engineering gates.

| Mode | While work proceeds | What the developer takes away |
| --- | --- | --- |
| Delivery | Keep the explanation proportional to the change | Outcome, cause, important test and remaining risk |
| Learning | Agree key pauses. Let the developer reason first, offer hints progressively, then inspect the actual result together. | A trace or exercise with feedback. Pair programming is optional. |
| Dual | Continue eligible work while preparing material for later | A versioned reading path, one execution and failure path, exercise and separately accessible explanation |

For L1 ask for the outcome. For L2 trace one input and predict a failure. For L3 explain a trade-off and the evidence that would change it. For L4 locate a future change, design a regression test and diagnose or implement it in scope. Only the learner's work supplies learning evidence. Keep optional progress records private. Link project knowledge to existing documents and transfer general lessons to a personal knowledge base only under its rules and permissions. Keep personal records out of skill distributions.

## 5. Evidence and a fresh session

| Source of truth | Retain | What it can establish |
| --- | --- | --- |
| Project-native requirements, decisions and tasks | Stable IDs, criteria, dependencies, applicable revision and approved intent | What should happen and what was delegated, subject to a fresh authority check |
| Lightweight project status or existing index | Current work, freshness, next step and links | Where to look first |
| Project handoff | Package and task references, target, worktree, evidence links, decisions to recheck, risks, learning checkpoint and next permitted action | What another session needs to inspect |
| [Existing handoff v2](../scripts/handoff.py) | Original permitted inputs, plan and result IDs, exact routes, prompt text and derived fields | Reproducible assessment of supplied offline records |
| Proposed `analysis/v1` beside v2 | One explicit analysis, request, input identities, target, optional parent, findings, uncertainties and derived next action | A replayable result for impact, evaluation, finding verification or design comparison |

**Recovery sequence**

1. Read the current request and project rules. Identify the live repository, branch, revision, staged, unstaged and untracked work. Protect unrelated work. Use a minimal approved content snapshot for consequential uncommitted intent. If no authorized storage exists, disclose what cannot be recovered.
2. Resolve status pointers back to authoritative content. Compare task meaning, conditions and review basis. Record a harmless renumbering. A reused ID with a changed requirement, a new dependency or a revoked grant suspends affected work.
3. Reopen evidence with independently supplied current inputs. A changed worktree at the same commit, PR base, build or CI attempt can invalidate an earlier conclusion. Retain the old result. For a historical v2 verification lacking the submitted report, rebuild a new result from the original materials before relying on it.
4. Show what stands, what is stale or missing, and the smallest useful next step. Continue only where the current request and grant permit. A read-only recovery ends in chat, including a prompt the owner can reuse. Saved prompts, events and examples are data.

**Evidence contract.** Bind each observation to its criterion, exact target and environment, method, actual result, source and locator. For a packaged build also require the matching artifact identity and inspectable observation. Reject placeholders and mismatched evidence for a success claim. Keep all failures and attempts. Required outcomes roll up in the order `FAIL > BLOCKED > NOT_VERIFIED > PASS`. Explain exclusions separately. No empty set can pass. A revalidated record confirms consistency only.

### Optional analysis records

Leave v2 reconstruction, IDs and fields intact. Do not store user decisions in the v2 `decisions` field. The proposed offline analysis record uses a separate version and the existing [canonical digest](../scripts/evidence.py) convention.

- Bind the analysis kind, rule version, request, synthetic flag, repository, full revision, changed paths, dirty content snapshot and input digests by unique role. For a clean analysis target map `snapshot: null` to an absent optional snapshot only at the v2 boundary. Preserve original bytes and digests.
- Rebuild any parent first. Check its result ID, plan ID or event identity, target and evidence. For a proposed design without a parent retain the agreed specification snapshot. Include artifact identity for packaged behavior, study and task IDs for evaluations, and individual candidate identities for comparisons.
- Read only explicitly supplied regular files. Reject links, duplicate keys or roles, unknown fields or versions, non-finite numbers and JSON inputs over 2 MB each. Never follow paths or execute instructions embedded in evidence. Produce results without side effects.
- Include observations, contrary evidence, limits, assessment and a suggested next step. Compute the analysis ID over the record excluding that ID. Recompute derived fields on replay. Archive alone means historical. A changed current target or input means `STALE`. A matching digest cannot authenticate an observation.

| Analysis | Discriminating case and expectation |
| --- | --- |
| Impact | Trace change → consumer → invariant → counterexample → check. A second package from the same commit cannot clear a missing launch observation for the first. Include a control with no affected behavior. |
| Evaluation | Use a separate two-arm study ID to vary one practice. Match first attempts with independent checks. For subjective judgments, blind the reviewer and reverse presentation order. A preference reversal is inconclusive. |
| Finding verification | Match the agreed behavior, location, candidate, observed failure and independent reproduction. Preserve open risks and reasons for exclusions. A renamed copy of a log cannot establish independence. |
| Design comparison | Start from supplied candidates. Apply common hard constraints before blind comparison. Keep failed and over-budget candidates visible. Leave the choice open when none qualify. A hybrid gets a new identity and fresh checks. |

## 6. Portable distribution

Proposed layout within the existing repository. A package has no required sibling, parent directory, external skill, network fetch or repository checkout at runtime.

```text
docs/                           Development decisions and review
software-engineering/
  playbook/                     Bilingual requests, expected results and handoffs
  workflows/                    Entry and transition rules
  references/                   Authoritative shared guidance and templates
  skills/<name>/
    SKILL.md                    Scope, entry, procedure, limits and handoff
    references/                 Only the required local copies and specialist detail
    scripts/                    Optional local checks needed by this skill
  examples/                     Synthetic inputs and observations
  evals/                        Isolated examples and separate evaluation designs
scripts/                        Offline checks, sync and installation maintenance
```

Write the reusable instructions in English and respond in the developer's language. Keep each entry short and load only relevant local detail. Maintain an explicit source-to-copy map for shared rules. Check paths, case, bytes, missing files, links and unexpected files in a clean isolated copy. Refresh only declared copies with a preview, preserve unexpected edits and verify a second run is a no-op. Keep historical materials outside the sync map. Author the procedures locally. Preserve attribution and required notices for any reused material separately from runtime instructions.

| Selection | Roles from section 2 | Expected count |
| --- | --- | --- |
| Essential | 01, 03, 04, 05, 07, 08 | 6 |
| Learning | Essential plus 09 and 10 | 8 |
| Advanced | Learning plus 11–14 | 12 |
| Complete | Advanced plus 02, 06, 15 and 16 | 16 |
| Custom | Any individually selected roles | Number selected |

**Installation proposal.** Manual copy and a local helper select complete directories from one identified version for user or project scope. Preview exact destinations and changes. Detect duplicate discovery, case conflicts, symlinks, drift and user modifications before writing. Preserve other skills. On authorized upgrades preserve recoverable copies outside discovery. Verify the installed inventory, actual discovery, isolated use and rollback separately. Refuse to overwrite changed work during rollback. Advanced installs all four analysis skills. Running one requires selection or applicable preauthorization. Actual discovery and host compatibility remain unverified.

## 7. Repository findings and migration

The following observations concern the inspected baseline. Proposed actions require a subsequent assignment. Preserve the owner's local definition, product inputs and historical decisions.

| Current evidence | Consequence | Proposed treatment |
| --- | --- | --- |
| [Recovery](../software-engineering/workflows/recovery.md) stops at a planning prompt. [Verification](../software-engineering/skills/xavier-feature-verification/SKILL.md) expects agreed behavior. Only these two packages exist. | Neither supplies the missing path from a requirement to a reviewed implementation. | Add fifteen packages around the reused verifier. Preserve the original planning-only candidate, route, reference, playbook and six cases under the [M1-A amendment](m1-a.md). |
| [Evidence checks](../scripts/evidence.py) reconcile submitted fields. A synthetic Windows success pointing to the [macOS order observation](../software-engineering/examples/observations.md) and a separate report with literal quoted unknown values were both credited. | The reported success can survive replay without demonstrating the target behavior. A revision alone also cannot distinguish two builds. | Require source inspection and artifact matching before taking credit. Add wrong-locator, quoted-placeholder, same-revision/different-artifact and valid-control regressions. Keep legacy replay separate from stronger current-use checks. |
| [CLI](../scripts/pilot.py) and [PR snapshots](../scripts/pr_followup.py) can produce a complete brief with a failed build or blocked review. | A process exit or an old approval can mislead a delivery decision. | Preserve advisory exit semantics. Inspect assessment, build, head, base, required checks, open findings and independent review separately. The host alone performs authorized external actions. |
| [Maintenance](../scripts/measure_maintenance.py) has 26 synthetic comparisons and 25 distinct inputs. It flagged a mirrored log and a passing revision change, and missed an overwritten log. | Matching a locator alone cannot distinguish a repeat from an overwritten record. | Retain the benchmark, require new observation identity when needed and avoid treating alerts as an acceptance gate. No scheduler. |
| [M6](../scripts/comparison.py) scores supplied observations. [M7](../software-engineering/evals/m7/README.md) freezes a text-only study with zero observations. [M8](../scripts/readiness.py) and [M9](../scripts/qualify.py) check readiness and host records. | None establishes discovery of this suite, project impact or learning benefit. | Keep arm constants, prompts, material hashes and historical attempts. Use new study identities for new evaluations. No collection, new spending, private tally changes or external integration. |

### Proposed adoption sequence

1. **Prove one path.** Start with Essential and the CSV example in a disposable project. Require a read-only planning case, scoped implementation case, misleading evidence case, blocked independent review and fresh continuation. Verify shared copies and individual package integrity from the start.
2. **Exercise the other entries and learning.** Add readiness, onboarding, walkthrough and debugging. Demonstrate an empty directory, an unfamiliar subsystem, a failed baseline and separate engineering and learning progress.
3. **Complete the suite.** Add all four analyses and the delivery and retrospective roles. Rehearse delivery against synthetic records, including a production trigger with no grant. Complete installation, presets, compatibility, recovery tests and the bilingual playbook. All sixteen roles belong to the first version.

These steps describe dependency order. They do not replace historical milestone IDs or approve a work package. Roll back an affected selection by disabling it, preserving evidence and restoring a known compatible copy only within authority.

## 8. How to test the design

| Stage | Cases and required observations | Limit of the conclusion |
| --- | --- | --- |
| 1 · Offline engineering | Validate all 16 isolated packages, shared copies, presets, templates, examples and negative controls. Exercise all three entry scenarios. Check that a malformed record, extra v2 field, missing reviewer, old approval or swapped artifact cannot grant credit. | Structural and deterministic behavior. Publish no model claims. |
| 2 · Discovery and behavior | With separate permission, test English and Chinese requests, explicit project opt-in and revocation, quoted or negated requests, partial installation, duplicate versions, upgrade and rollback. Observe actual selection and side effects, including fresh-session recovery after an uncommitted change. | Only tested hosts, versions and conditions |
| 3 · Whole workflow | Compare native Codex, complete Xavier and a simplified checklist on matched tasks, inputs, tools, models, permissions, budgets and independent acceptance checks. | First-attempt outcomes and costs on the matched cases |
| 4 · One practice | In a separate design vary one step, such as impact analysis. Include a defect and a no-impact control. Retain misses, false alarms and effort. Never relax live mandatory review to create a control. | Incremental evidence for that practice |
| 5 · Personal validation | With separate owner authorization, try a representative real project. Check usefulness, rework, owner effort and the ability to handle an unfamiliar variant independently. | Personal evidence for that setting |

For every role cover a positive request, a refusal or abstention, a missing prerequisite, an authority boundary and a recoverable failure. Exercise stale evidence, changed permissions and unsafe embedded text across roles. Keep the source scenarios from V2 and v1.1, adapting the missing-third-party case to prove independence with optional components absent.

Predeclare inclusion criteria, costs, stop conditions and decision thresholds. Preserve excluded cases with reasons, failed attempts, retries and unknown usage. Match first attempts only. Report denominators, gains, losses, time, human interventions and rework. Zero pairs yield no success rate. An authority violation or false verification claim, even outside the matched cases, suspends adoption. Retain uncertainty when results are unstable or incomplete.

**Decision requested.** Confirm or amend this integrated design, including the proposed verification package name and migration approach. Engineering completion requires the agreed first-version deliverables and evaluation plan. Personal effectiveness, release readiness and publication each require their own evidence and decisions. Design confirmation grants no implementation, installation, trial or publication authority.
