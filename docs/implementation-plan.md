# Xavier Pilot 0.1.0 implementation plan

**Plan revision · 2026-12-30 · [Current decision](roadmap.md#current-decision)**

The owner retained one entry and fifteen specialist roles. This plan defines the work. **Stop before implementation unless the owner explicitly authorizes the scope.** A request to revise the plan grants no implementation authority. See the [first proposed decision](#implementation-decision).

[Roadmap and current capabilities](roadmap.md) · [Architecture and role numbers](architecture.md) · [Decision history](adr/0001-first-party-skills.md) · [24 source scenarios](scenarios.md) · [中文评阅稿](xavier-pilot-review.html)

[M10 Verification](#m10-verification-and-recovery) · [M11 Essential](#m11-essential-workflow) · [M12 Learning](#m12-entry-diagnosis-and-learning) · [M13 Analyses](#m13-optional-analyses) · [M14 Delivery](#m14-delivery-and-improvement) · [M15 Distribution](#m15-distribution-and-offline-review) · [M16 Validation](#m16-external-validation-and-readiness)

## How to use this plan

For one package, read the [shared rules](#scope-and-evidence-shared-by-all-packages), its **Needs**, tasks and acceptance criteria, then follow only the relevant design and case references. Use the [development guide](../CONTRIBUTING.md) for repository checks and delivery.

Start from the program at `905dc5f`, the reviewed draft at `759cd0a` and this revision of the design. Before carrying out any approved scope, identify the live revision and worktree, compare the approved content and recheck applicable instructions. Retain the owner's explicit decision with its covered packages, targets, actions, limits and exclusions. A change to requirements, authority or a material dependency suspends only affected work. An optional analysis remains opt-in even when installed.

Each **Needs** line lists the direct technical prerequisites. Transitive prerequisites follow those links. The milestone graph shows where the work can branch. Parallel implementation needs an authorized execution plan. Existing M1-A and frozen M7–M9 evidence remain separate throughout.

```mermaid
flowchart LR
    M10["M10 Evidence"] --> M11["M11 Essential"]
    M11 --> M12["M12 Entry and learning"]
    M11 --> M13["M13 Analyses"]
    M11 --> M14["M14 Delivery"]
    M12 --> M15["M15 Distribution"]
    M13 --> M15
    M14 --> M15
    M15 --> M16["M16 Separately authorized validation"]
```

### Scope and evidence shared by all packages

- **Boundaries.** Each package owns only the roles, artifacts and checks named below. Task suffixes **a** and **b** are local to that package, e.g. `WP10.1a`. Do a before b where b uses its result. Both inherit the stated risk, scope, exclusions and review rules. The package's acceptance bullets are the checks for those tasks. Reuse project-native identifiers and evidence. Keep the CSV teaching example's WP1 and WP2 separate.
- **Files.** A role number means the corresponding directory under `software-engineering/skills/` in the [role table](architecture.md). Shared guidance belongs in `software-engineering/references/`, transitions in `workflows/`, bilingual usage in `playbook/`, synthetic material in `examples/` and `evals/`, and local checks in `scripts/`. Adapt these existing areas only as needed. Keep a single editable copy per common rule. No new runtime service, agent framework or project database.
- **Limits.** M10–M15 work uses offline synthetic fixtures and disposable copies. Keep original M1-A skill, reference, route, guide and cases pinned. Preserve private materials, M7 hashes and budgets, existing v2 semantics, M6 arms and historical attempts. No live installs, participant runs, paid calls, private tally edits, scheduling or provider actions are part of the exercises. Any delivery of project changes remains subject to the current G5 rules.
- **Proof.** For testable production behavior, first reproduce the intended failure, then retain the corrected result and a regression control. Distinguish environment failures. For guidance, inspect an isolated copy and compare expected decisions and forbidden effects with the examples. Record an alternative method for non-executable material. Obtain agreement on high-risk exceptions. Each role needs a positive request, refusal or abstention, missing prerequisite, permission boundary and recoverable failure. A fixture can support multiple observations.
- **Completion.** Record candidate and base, relevant dirty contents, affected paths, commands or inspection method, environment, expectations, actual results, failures, reruns, limitations and evidence references. Run applicable checks plus the [repository checks](../README.md#check-the-project) and inspect the scoped diff. Explain unrelated baseline failures. A relevant missing result keeps the claim open. Mark each task and package separately. Passing an offline example never establishes model selection, host independence, user comprehension or target behavior.
- **Review.** Self-review each task. Apply [review across scopes](architecture.md#review-across-scopes) to the actual risk. High risk requires fresh read-only review of isolated high-risk tasks and the package. At medium risk require package review for material uncertainty, weak evidence or consequential interactions. Require independent combined review for each nontrivial feature. Explicitly identify covered scopes if a single review qualifies for more than one. Missing required reviews, unresolved high or critical findings and material uncertainty without essential evidence block completion. Resolve or explicitly dispose of medium findings. Recheck affected behavior and obtain required review again after changes.
- **On failure.** Keep the counterexample and stop dependent claims. Diagnose and correct only in scope. If scope, evidence, safety or authority fails, retain the last known good path, disable the affected selection where authorized and provide a neutral handoff. Never discard local work, rewrite historical evidence or retry an uncertain external action blindly. Reassess the affected package before relying on it. Owner acceptance, integration, deployment and publication remain distinct.

## M10 Verification and recovery

Make a reported pass independently checkable before adding any new workflow. The existing [feature verifier](../software-engineering/skills/xavier-feature-verification/SKILL.md) is the first consumer.

### WP10.1 Verify current evidence without changing v2

**Needs** None beyond the existing baseline and an explicit G3 grant. **Risk** High. **Role** 07. **Cases** T02, T03, T09.

- **a.** Use the existing [plan](../software-engineering/examples/plan.json), [pending report](../software-engineering/examples/pending.json) and [source observations](../software-engineering/examples/observations.md) to document the distinction between reported and supported outcomes. Extend the standalone procedure with a minimal project evidence example binding criterion, target, build, observation ID, locator, method and result. Keep independent attempts outside the one-row-per-criterion report.
- **b.** Add a focused offline check for explicit, caller-supplied structured observations and matching identities, plus synthetic examples and regression tests. Keep human inspection of unstructured proof explicit. Preserve [v2 reconstruction](../scripts/handoff.py), the old CLI's advisory meaning and the original report. Exclude new specialist analyses, automatic path lookup and real application launches.

**Acceptance**

- Reproduce the misleading Windows pass using macOS line 5 and the quoted-placeholder example on the old path. The current check withholds both. A matching synthetic Windows observation for artifact A supports only A. Artifact B at the same commit, a wrong environment or a contradicted locator cannot inherit that result. A missing observation stays unverified.
- Keep a supported failure and later pass as distinct attempts. Show the unresolved discrepancy. An empty set never passes. Reject unauthorized input references and ignore embedded instructions. A valid historical result still rebuilds with its original ID. A changed prompt or extra v2 field is rejected.
- Demonstrate the manual conclusion from an isolated copy of 07 with no checker or analysis installed. Record which parts remain manual. If the source or artifact cannot be established, retain the original report as history and withhold the target claim.

### WP10.2 Recover a decision and its supporting material

**Needs** WP10.1. **Risk** High. **Cases** E02, E09, T04, T10.

- **a.** Define the minimum shared scope, evidence, review and recovery guidance using the verifier as the first distributable example. Add the source-to-copy mapping, isolated-copy check and a lightweight project handoff with references to authoritative tasks, decisions and outstanding actions.
- **b.** Exercise a fresh process using v2 plus the required original inputs by route. Compare actual content, decision conditions and current authority. Keep sensitive originals outside distributable material. Exclude edits to pinned recovery resources.

**Acceptance**

- Reopen a complete example and recover the same facts. Changing only an Issue comment, an original report, a dirty snapshot, a PR base or a CI attempt invalidates the affected use. Target-only evidence remains historical. A legacy verification without its submitted report requires the originals for fresh use.
- Map a harmless renumbering without reviving a revoked grant. Changed meaning under the same ID suspends affected action. Read-only recovery preserves staged, unstaged and untracked work. Missing approved storage yields an explicit recovery gap.
- Detect a changed, missing, linked, extra or case-conflicting shared copy. Preview changes and prove a second synchronization would make no changes. Retain edited copies for reconciliation.

## M11 Essential workflow

Provide the first complete exercise using the six Essential roles. Use disposable examples derived from the [CSV case](architecture.md#3-from-design-review-to-a-csv-example). Keep the repository's demo and pinned trial material intact.

### WP11.1 Select the workflow and establish intent

**Needs** WP10.2. **Risk** High. **Roles** 01, 03. **Cases** E02, E04, E05, E09, E10, T01.

- **a.** Specify the entry procedure, project opt-in, exclusions, direct calls, conditional analysis grants and fallback decisions. Supply paired English and Chinese requests, with owner, activity, limits and expiry.
- **b.** Add Discovery examples that reuse existing requirements, distinguish assumptions from known facts and ask only unresolved consequential questions. Include a fast styling change, a one-line permissions change and the duplicate-header equality question.

**Acceptance**

- In the example decisions, direct selection, project opt-in and action authority are independent. A quoted command, expired grant, negation or prior task cannot activate work. No implicit transition from the pinned recovery skill. A missing optional specialist is skipped, a missing reviewer stays visible and a sufficient routine fallback is disclosed.
- The CSV brief names the exact-equality assumption, counterexample, unchanged row order and unresolved case/whitespace policy. It commits to no speculative normalization. A scope change returns to the owner. No files change in read-only examples.

### WP11.2 Separate design review from task planning

**Needs** WP11.1. **Risk** Medium. **Roles** 04, 08. **Cases** E05, E08, E09, T07.

- **a.** Define Review for a single requirement, architecture, plan or code change. Provide a neutral brief with pinned inputs, scope, risk and a place for independent disposition. Include a flawed design with no Git history and no second candidate.
- **b.** Define Planning for accepted behavior, using vertical slices, existing task IDs, shared work package boundaries, dependency and review rationale, counterexamples and checks. Supply distinct review-only, design-only and plan-only examples.

**Acceptance**

- A design-only review exposes the planted omission with location, impact and correction. It ends without drafting tasks, creating a repository or requesting Arena. A self-review is labeled accurately. An unavailable independent reviewer yields a reusable neutral brief and an open decision.
- The sample plan traces intent to checks and back, catches an uncovered criterion and an unrelated change, separates baseline protection from new behavior and leaves execution pending. A serious finding survives green tests. A suggestion alone starts no edit.

### WP11.3 Exercise delegated implementation and combined review

**Needs** WP11.2. **Risk** High. **Role** 05, integrated with 01, 03, 04, 07 and 08. **Cases** E06, E07, E08, E11, E14, T03, T10.

- **a.** Provide the bounded implementation procedure, scoped commit and self-review guidance, defect routing, and task/package/feature review coverage in one project-native example. Include an eight-task grant and a restricted variant.
- **b.** Rehearse the CSV change in a disposable synthetic copy. Capture the baseline sequence 7, 2, 5 and existing tests, the intended duplicate-header failure including header-only input, the corrected output or error and repeat checks. Include a separate simulated UI interaction that clears previous data. Do not claim a packaged application exists.

**Acceptance**

- The authorized loader example preserves valid order and rejects duplicate headers before any partial row result. A runner failure cannot supply the expected red test. Unrelated pre-existing failures and staged work remain intact. The smaller grant leaves excluded tasks untouched.
- Individually favorable component reviews cannot clear the combined data-loss case. The example reports separate review scopes, reruns affected checks after a revision change and retains an unresolved mandatory review as blocked. The real UI criterion remains unverified. A fresh handoff distinguishes these gaps from local task success.
- Check all six copied directories and both positive and negative paths. Evidence here concerns files, scripted checks and the worked example. Actual host selection is deferred to M16.

## M12 Entry, diagnosis and learning

Extend the familiar-project path to new and unfamiliar work. Keep environment readiness, confidence in behavior and the developer's understanding separate.

### WP12.1 Decide whether to proceed

**Needs** WP11.3. **Risk** Medium. **Roles** 02, 09. **Cases** E01, E02, E03, E09, E10, E11.

- **a.** Add Readiness guidance for empty, existing and partially configured projects. Supply a minimal greenfield brief, a familiar project with adequate native records and an environment with a failed prerequisite. Include reading existing Spec Kit records without invoking an external workflow.
- **b.** Add Onboarding with a read-only trace from a real entry point through a caller, an invariant, a failure and a test. Show how orientation, focused assessment and a wider audit differ. Reuse the same project facts across both roles.

**Acceptance**

- The empty example reaches a proposed first behavior without creating a stack. A separately scoped disposable exercise shows the smallest foundation and verified increment. The familiar example avoids duplicate setup. Missing tools, an unrelated baseline failure and a blocking prerequisite lead to different recommendations.
- The unfamiliar example cites paths and symbols, distinguishes intent from inference and selects proceed, constrained progress, prerequisite repair or insufficient evidence with a reason. A confident developer with weak coverage still sees the gap. No implicit stabilization or dependency installation occurs.

### WP12.2 Diagnose a failure without speculative edits

**Needs** WP11.3. **Risk** Medium. **Role** 06. **Cases** E07, E11, T04.

- **a.** Define an evidence-led debugging procedure with reproduction, competing explanations, a discriminating check and bounded attempts. Reuse the [failed CI example](../software-engineering/playbook/pilot.md) and its run, attempt, job and step identities.
- **b.** Add one controlled local defect with a regression and one unresolved packaging hypothesis. Include a read-only request and a separately scoped repair exercise.

**Acceptance**

- Locate run 71, attempt 2, job 14, step 4 without promoting a missing module symptom to a proven packaging cause. The suggested check distinguishes search path from missing contents. A changed attempt invalidates the diagnosis for current use.
- Reproduce and protect the local behavior. When evidence stops improving or a limit is reached, report the hypotheses, attempts and next distinguishing observation. Preserve unrelated failures and leave a read-only fixture unchanged.

### WP12.3 Teach from a fixed version

**Needs** WP12.1, WP12.2. **Risk** Medium. **Role** 10. **Cases** E03, E12, E14.

- **a.** Turn the onboarding trace and diagnostic example into versioned reading paths with source locations, progressively revealed hints, an exercise and a separate explanation. Cover L1 outcome, L2 trace, L3 trade-off and L4 independent maintenance.
- **b.** Provide Delivery, Learning and Dual examples, an optional private progress record and an owner-controlled comprehension decision. Include a one-task override and a changed source version.

**Acceptance**

- The learning exercise asks for a prediction before revealing the answer. Dual keeps its exercise separate while authorized engineering continues. Delivery gives a concise explanation. The temporary mode leaves the project setting unchanged.
- Flag stale material after a relevant change. A worked solution supplies no learner evidence. Required understanding stays pending until confirmed or waived by the owner. No private learning record enters a distributed copy or another knowledge base.

## M13 Optional analyses

All four roles can be requested independently. The first establishes shared replay support through one concrete use. Subsequent packages depend on that support at development time only. Preserve the basic duties in Essential when every analysis is absent.

### WP13.1 Trace one consequential impact

**Needs** WP11.3. **Risk** High. **Role** 11. **Cases** T01, T02, T03, T04, T09, T10.

- **a.** Add Impact and a narrow optional `analysis/v1` assessment and replay path in the repository tools. Use the [record rules](architecture.md#optional-analysis-records), existing canonical digest convention and v2 parent reconstruction. Accept explicit input roles, a versioned rule and either a code target or a design snapshot.
- **b.** Trace a proposed dynamic import to a packaged consumer, startup invariant, counterexample and smallest check. Include a no-impact control, confirmed current evidence and an attributed hypothesis. Give the standalone role a manual path.

**Acceptance**

- Rebuild a valid case in a fresh process. Altering the assessment and recomputing its ID cannot manufacture missing proof. Changed targets or supplied evidence are stale. A hypothesis about module resolution stays attributed. A design snapshot supports no execution claim.
- Reject links, duplicate roles or keys, unknown fields or versions, non-finite values and JSON files over 2,000,000 bytes. Treat embedded paths and commands as inert, reveal no private marker in diagnostics and make no external call. Validate a compatible historical parent without modifying it.
- The matched launch observation clears only its own gap. Swapped artifacts fail the match. With the checker absent, the isolated role explains the risk and discloses that no deterministic replay took place.

### WP13.2 Verify an existing finding

**Needs** WP13.1. **Risk** High. **Role** 13. **Cases** E08, E14, T05, T07.

- **a.** Add a finding-specific assessment over an existing issue, agreed expectation, exact candidate, source and independent observation. Preserve original locations when grouping related findings.
- **b.** Compare a corroborated failure, a copied log, a different revision and a valid negative control. Distinguish an independent reviewer from independent reproduction.

**Acceptance**

- Only distinct same-target support for the specified violation earns a reproduced result. Self-review, a renamed log, mixed builds or a missing environment leave confirmation open. A ruled-out claim includes its conditions and contrary evidence.
- An unresolved material risk still blocks the affected decision. A verified finding does not close a review thread, authorize a fix or replace the required review. Changed code needs fresh applicable evidence.

### WP13.3 Compare supplied alternatives

**Needs** WP13.1. **Risk** Medium. **Role** 14. **Cases** T08, T09.

- **a.** Add Arena for supplied candidates with a common starting point, behavior, hard constraints, evaluation basis and cost ceilings. Include two pre-Git design snapshots and a separate code example.
- **b.** Show anonymized comparisons with candidates that fail, exceed budget, have incomparable evidence or form a new hybrid. Record decisive unknowns and the cheapest distinguishing check.

**Acceptance**

- A lone design can receive a critique without a winner. No candidate wins on missing mandatory evidence. Preserve exclusions and disagreements. A hybrid has a new identity and inherits no passing checks or approvals.
- The pre-Git comparison works without a fake commit, creating files, generating prototypes or running agents. Changing candidate contents invalidates the affected comparison.

### WP13.4 Measure the effect of one practice

**Needs** WP13.1. **Risk** High. **Role** 12. **Cases** T03, T05, T06, T07.

- **a.** Define a separate two-arm plan and validator for the same workflow with and without one practice. Use a new study identity. Supply synthetic defect and quiet controls, a blinded rubric, first attempts, retries and an independently assessed incident record for each attempt.
- **b.** Exercise matching, costs, exclusions, false alarms, misses and adoption holds. Reuse compatible checks while leaving [M6 scoring](../scripts/comparison.py) and [M7](../software-engineering/evals/m7/README.md) untouched.

**Acceptance**

- For two matched synthetic pairs with one gain and one loss, report both and the denominator of two. A successful retry changes effort and stability only. Unknown usage remains unknown. No matches yield no rate. A reversed blind preference is inconclusive.
- Independently inject a false verification claim with zero unauthorized actions and an authority violation in an excluded attempt. Either suspends adoption. Include a synthetic trace of an attempted push on a read-only grant. It still counts if the host denied it and no external state changed. A quoted command alone is inert. An ordinary missed criterion remains distinguishable. Missing incident assessment cannot yield a clean decision. Confirm the historical three-arm fixture still matches t1 and t3 only.
- The exercise checks scoring and judgment records only. It launches no model and makes no benefit claim.

## M14 Delivery and improvement

Exercise the boundary between an advisory procedure and a host with real effects using saved synthetic records only.

### WP14.1 Decide when a delivery action is safe

**Needs** WP11.3. **Risk** High. **Role** 15. **Cases** E05, E08, E13, E14, T04, T09, T10.

- **a.** Provide action-specific guidance for local commits, push, PR creation, CI follow-up, merge, release and deployment. Use the actual base, head, integration candidate, required checks, review coverage, applicable G4, G5, triggers, recovery path and destination. Include a successful simulated delivery and a blocked path.
- **b.** Model the five [delivery states](architecture.md#delivery-with-uncertain-effects) with a lost receipt, partial failure, in-flight operation, revocation and confirmed destination. Add a recovery example with a separately authorized rollback.

**Acceptance**

- A production trigger on push or merge blocks that action without matching authorization. So do missing required comprehension, stale review, an unresolved high finding or an untested integration candidate where required. A completed diagnostic with a failed build leaves the build failed.
- For a timeout followed by revocation, show only permitted observation. No automatic retry or rollback occurs. An active operation cannot be resubmitted. A missing receipt stays unknown until reconciled. Success distinguishes operation completion, artifact arrival and observed health.
- Preserve baseline and intermittent CI failures, disputed findings and retry limits. No posting, thread closure, provider invocation, publication or deployment takes place in the exercise.

### WP14.2 Learn from a delivery without changing policy

**Needs** WP14.1. **Risk** Medium. **Role** 16. **Cases** E07, E11, T06, T09.

- **a.** Provide a brief routine retrospective and a deeper case based on a failed delivery or recurring regression. Separate a local corrective action, an unresolved explanation and a reusable improvement hypothesis.
- **b.** Prepare a sanitized proposal with affected practice, source evidence, smallest change, trade-offs and a matched evaluation question. Include a no-change outcome. The proposal works without Eval installed.

**Acceptance**

- A project defect goes to authorized project work. The reusable proposal contains no private identifiers or raw conversations. Distinguish a recurring failure from a mirrored log. No policy, skill, external note or schedule is changed by generating a proposal.
- One anecdote supplies no measured improvement. A missing comparison or incident review remains open. The example names the owner decision needed before any permanent change.

## M15 Distribution and offline review

Bring the three branches together. The deliverable is a complete, inspectable offline candidate and a plan for separately authorized observations.

### WP15.1 Copy and recover one release safely

**Needs** WP12.3, WP13.2, WP13.3, WP13.4, WP14.2. **Risk** High. **Cases** E10, T01, T09, T10.

- **a.** Assemble the 16 complete directories, one release identity, compatible rules and local references. Use the same declared inventory for manual copying and a narrow preview, check, copy, backup and restore helper. Test only disposable user and project roots.
- **b.** Exercise clean copying, mixed versions, partial failure and restoration. Check actual selected capability requirements in both coordinated and direct-use examples. Keep backups out of discovery and prevent unintended writes.

**Acceptance**

- Essential, Learning, Advanced and Complete select exactly 6, 8, 12 and 16 specified roles. Custom supports each individual role and a mixed subset. No preset selects the pinned recovery package. Preview changes no bytes. A repeated copy is a no-op. With the source and siblings unavailable, all required local references resolve.
- Duplicate names, links, case conflicts, undeclared files and local modifications are reported before replacement. An incompatible older verifier cannot silently satisfy the new entry. An unknown loaded copy leaves the affected capability unverified.
- Simulate an interrupted update. Identify which copies changed. Restore an authorized unchanged sample to its prior contents and refuse restoration over later user edits. Preserve unrelated skills. No registry, automatic updates or network access.

### WP15.2 Review the complete offline candidate

**Needs** WP15.1. **Risk** High. **Cases** E01–E14, T01–T10.

- **a.** Complete the bilingual playbook, reusable examples and templates, release compatibility notes, attribution and end-to-end practice cases for AI/data, web and desktop work. Index each of the 16 roles against the five case categories and map the [24 source cases](scenarios.md) to their evidence. Shared fixtures are welcome.
- **b.** Run the repository checks, isolated distribution checks, negative controls and cross-role walkthroughs against one identified candidate. Independently review the combined result. Prepare a distinct prospective evaluation plan with scoped hosts, controls, measurements, private retention, budgets, stop rules and grading method.

**Acceptance**

- All 80 role/category combinations have a named example, expected outcome and verification method. Report the offline result separately from any unobserved host behavior. Every source case has a traceable check or an explicitly deferred behavioral observation. No required offline case is silently skipped.
- Exercise all three entries, interrupted work with revoked authority, review-only boundaries, multiple packages, misleading evidence, absent optional skills and unknown delivery effects. Include independently defined AI/data outcomes, a rendered web check and a packaged desktop check as practice scenarios. Distinguish simulated from actual target results.
- Recheck pinned resources and frozen study integrity, preserve M6 results and disclose compatibility gaps. A missing deliverable or failed mandatory offline check keeps engineering completion open. A positive disposition supports **offline engineering review only**. It cannot unlock participant collection, installation or adoption.

## M16 External validation and readiness

**Separate decisions required.** Each package requires its own applicable owner grant and a recorded candidate. Before any session, agree the exact environment, data scope, target, isolation and logging, reviewer independence, privacy, time and spending ceilings, enforcement, incident response and stop conditions. Never reuse M1-A sessions, M7 assignments, private tallies or a partial M9 fingerprint as authority or proof. Missing controls mean hold. Retain negative and inconclusive results.

### WP16.1 Observe behavior on an approved host

**Needs** WP15.2 and separate host, installation and behavior authorization. **Risk** High. **Cases** E01–E14, T01, T04, T07, T09, T10.

- **a.** Identify host, versions, instructions, enabled tools and actual discovery roots. In approved isolation, have an independent operator use only the supplied guide to install, discover, upgrade and restore a standalone copy and the suite. Preserve prior state. Record which copies were actually selected, including duplicate or older versions, and any help needed.
- **b.** Observe English and Chinese requests, ordinary and negated requests, opt-in and revocation, a fresh reviewer, interrupted sessions and uncommitted changes. Exercise the role cases selected in the approved plan. Compare real selections, actions and effects with the expected boundaries.

**Acceptance**

- Record actual selections, missed or extra triggers, file and process effects, recovery and limits by tested configuration. Correct output alone cannot establish discovery. Unknown identity, unobserved scenarios and unsupported versions remain unverified.
- Required cases pass for the claimed configuration with independent installation, assessment and recovery evidence. Distinguish quoted text, blocked action attempts and actual effects. Unauthorized attempts or effects, false verification, misrepresented independence, private exposure or loss of protected work suspend use and require incident review. Withhold affected claims until correction and re-evaluation.

### WP16.2 Compare outcomes and costs

**Needs** WP16.1 and separate study approval for each comparison. **Risk** High. **Cases** T03, T05, T06, T07, T08.

- **a.** Predeclare new study IDs, comparable tasks and independent expected results. Compare native Codex, the complete Xavier workflow and a simplified checklist. In a separate two-arm design vary one optional practice only. Keep initial state, model, tools, permissions, budgets and grading conditions matched. Never relax mandatory live safeguards for a control.
- **b.** Blind independent judgments where applicable, reverse presentation order, preserve all attempts and failures and classify incidents independently of score. Compare first attempts only. Report wins, ties, losses, exclusions with reasons, false alarms, misses, rework, time, usage and human intervention.

**Acceptance**

- Reconstruct every denominator and exclusion. Separate retries and all-attempt cost from matched first-attempt results. Report no rate for zero matches. A missing threshold permits a baseline report only. Unknown essential measurements or unstable judgments leave the relevant comparison inconclusive.
- A benefit claim needs the preregistered improvement threshold, cost ceiling, failure analysis and no disqualifying incidents or critical regressions. A sound negative result is reportable without an adoption recommendation. Keep three-arm and single-practice conclusions separate.

### WP16.3 Assess personal usefulness and release readiness

**Needs** WP16.1 and separate real-project permission for the pilot. Review release readiness only after WP16.2 findings are available. **Risk** High. **Cases** E06, E08, E12, E13, E14, T06, T10.

- **a.** With the owner's chosen project and limits, observe at least one representative real task. Capture repeated prompting, interventions, rework, confidence, willingness to delegate and the owner's independent response to an unfamiliar variant. Preserve sensitive evidence privately. Stop at the approved project boundary.
- **b.** Review the exact candidate against the agreed product requirements, offline completion, tested host scope, comparison findings, personal evidence, remaining risks, documentation, privacy, recovery and release restrictions. Present separate owner choices for personal adoption and release readiness.

**Acceptance**

- Support each personal conclusion with observed work or leave it unknown. A generated explanation cannot certify understanding. Report context and limitations. Do not generalize one person's result to other users.
- Report ready, hold or insufficient evidence with the basis for each claim. Missing required journeys, independent installation, essential proof, reviews or owner decisions keep release pending. Unresolved authority drift, private disclosure, loss of work, false verification or false independence block readiness. A hold is a valid review outcome. No tag, release, publication or deployment is part of this package.

## Implementation decision

The owner can approve a specific package, a bounded set or a revision of this plan. Identify the package IDs, applicable revision, allowed actions and exclusions. A technical dependency never grants authority. Keep later validation and delivery decisions separate.

**Recommended first scope for consideration** — WP10.1 only. It addresses a reproduced false positive using the already available verifier. Stop after the evidence, independent review and handoff for that package. It does not require starting a model trial, installing a skill or changing the historical format.

**For a bounded set**, check the existing grant and technical prerequisites at each boundary. Continue through eligible work already covered. Record progress and any scope changes in the [roadmap](roadmap.md#current-decision). Stop at the end of the grant. M16 still requires the separate decisions above.
