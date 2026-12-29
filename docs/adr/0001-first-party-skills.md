# Give Xavier one entry point and independently usable specialist skills

In the first redesign interview, the owner chose one [entry skill](../../GLOSSARY.md) and multiple directly usable specialist skills (Q2 B). Developers can delegate a whole outcome or ask for a single step such as a review. Xavier supplies its own procedures so neither path requires another author's skill.

The first version covers the development workflow from requirements through testing, review, acceptance preparation and learning, alongside impact analysis, workflow evaluation, finding verification and design comparison (Q1 C). This increases the scope of the first version while making all four analyses available for the same development work.

## Coordination and direct use

In round 2 the owner chose a coordinating entry point (Q7 B) and separate skills by engineering responsibility (Q8 B). The entry point identifies the current stage, carries forward relevant context, coordinates the selected work, checks completion and suggests the next step. Each specialist remains usable on its own. This gives the developer a short path to a specific result at the cost of maintaining consistent guidance across more packages.

The selected design has 16 roles. The owner chose `xavier-pilot` as the entry name. The [revised architecture](../architecture.md) maps each role to a package.

| Area | Roles |
| --- | --- |
| Entry | Development coordination |
| Project and requirements | Project readiness, discovery, planning |
| Engineering | Implementation, debugging, verification, review |
| Understanding | Onboarding, walkthrough |
| Specialist analyses | Impact analysis, workflow evaluation, finding verification, design comparison |
| Delivery and improvement | Delivery, retrospective |

The design changes the earlier [six-candidate proposal](../m0-foundation.md). Keep the [pinned recovery package](../m1-a.md) intact. The table describes responsibilities, not an instruction to rename or replace installed skills.

## Owner choices for the first version

- **Q3 A + D + E, refined by Q5 C.** Recommend Delivery, Learning or Dual Mode based on the project and let the owner choose. Support a project default and a temporary override for one task. A temporary choice leaves the project default intact.
- **Q4 B + optional E, refined by Q6 A.** Delegate by work package by default. The owner may enable risk-adaptive checkpoints. Risk can change the level of scrutiny within a grant. Only the owner can expand the grant.
- **Q9 B + optional C, refined by Q16 E with B as the default.** Recommend useful analyses for the owner to select. The owner can explicitly preauthorize them for a named work package or feature. By default that grant ends on completion or revocation. The owner can also configure authorization by project and by individual analysis, including separate conditions and limits. A recommendation alone grants no permission.
- **Q10 C, then D.** Engineering completion requires self-contained skills, reference material, examples, templates, a usage guide, deterministic checks, positive and negative tests, a behavior evaluation plan and end-to-end practice cases. Assess personal effectiveness later through real project use and matched comparisons. Engineering completion alone gives no evidence of personal benefit.

## From requirements to tasks

In round 3 the owner chose how discovery and planning should work together.

- **Q11 D, default C.** Start with a deep interview that challenges assumptions and tests business rules with counterexamples. Adapt the depth to risk. Look up repository facts before asking the owner for decisions.
- **Q12 C.** Use the project's existing records and task identifiers. Keep one authoritative source per responsibility and add detail in proportion to the work.
- **Q13 D.** Prefer [vertical slices](../../GLOSSARY.md). Order work by risk and dependencies. A prerequisite can be a separate task when it has a verifiable outcome.
- **Q14 C, refined by Q17 D.** Each task needs an ID, objective and expected behavior, scope and exclusions, acceptance criteria and a verification method. The standard task also identifies the requirement, dependencies, risk and review needs. Small low-risk tasks may use just the core. Add applicable failure scenarios, counterexamples and recovery plans for high-risk tasks. Reference shared work package details once. Keep planned checks separate from observed evidence.
- **Q15 D + C.** Select tasks that teach transferable concepts or critical behavior. Delivery Mode gives a concise explanation. Learning Mode gives the developer a chance to reason through key decisions first. Dual Mode pairs autonomous progress with learning material and exercises linked to the relevant tasks.

## Tests and review

Round 4 sets the quality requirements for those tasks. The owner chose risk-based review to catch consequential defects early while keeping routine changes lightweight.

- **Q18 B + D, default B.** For testable production behavior, establish the expectation, observe the intended test failure, implement the smallest correct change, then refactor and recheck. Reproduce defects before fixing them and protect existing behavior before refactoring. Use appropriate checks for UI, documentation, configuration and experiments. Explain exceptions and the alternative evidence. High-risk exceptions need an agreed alternative. Projects can set stricter rules.
- **Q19 D, optional E.** Assess requirements, scenarios, risks, code and branches, regressions, integration and target environments. Honor existing coverage thresholds. Projects may add numerical gates. A high percentage cannot close a missing behavioral check.
- **Q20 C + D.** Reproduce the failure and test a hypothesis. If it persists, design a check that distinguishes competing explanations. Stop editing when repeated attempts yield no new evidence. Revisit assumptions and seek independent diagnosis where authorized. Escalate material decisions and risks to the owner. Allow configurable attempt, time and resource limits. Never weaken checks to obtain a pass.
- **Q21 C.** Self-review each task. Review high-risk tasks independently while the change is still isolated. Require independent work package review for high risk and for material uncertainty, weak evidence or consequential interactions at medium risk. Require independent feature review for nontrivial features. One review can cover a single-package feature when it explicitly assesses both scopes.
- **Q22 D, optional E.** Use a fresh, read-only reviewer with a neutral brief, the agreed behavior, exact changes and evidence. Add specialists for distinct material risks. Offer focused human review and preserve mandatory human decisions. If required independent review is unavailable, record the gap and prepare a fresh-session review request.
- **Q23 B + D.** Separate confirmed defects, unconfirmed risks and suggestions. Resolve in-scope defects autonomously, rerun affected checks and obtain required re-review of the changed candidate. Escalate scope or major design changes. Unresolved critical or high findings and significant risks lacking essential evidence block acceptance. Medium findings require correction or explicit disposition. Low findings may be tracked for later.

## Delivery and improvement

Round 5 separates the capabilities of the delivery skill from the authority to use them. The host performs authorized operations. The existing offline tools remain advisory.

- **Q24 D + E, default D.** Support local Git, pushes to established remotes, pull requests, CI, merging, development and test deployments, health checks and rollback preparation. Make the scope configurable per project. Check deployment triggers before pushing or merging. Production, including automatic deployment, requires explicit or standing authorization for the project and target.
- **Q25 D.** Follow project conventions and choose branch, commit and pull request boundaries by risk and dependency. Keep commits focused and verified. Group related work on a feature branch, split independently deliverable changes and isolate high-risk migrations. Parallel implementation needs an authorized plan.
- **Q26 C + D.** Classify CI failures and review feedback. Fix attributable regressions and confirmed defects in scope, add relevant tests, then verify the new candidate. Preserve evidence of intermittent and unrelated baseline failures. Investigate disputed findings and escalate changes in intent or architecture. Allow project limits on fixes, retries, wait time and external comments. Posting requires authorization.
- **Q27 C + D.** Configure merge conditions by risk, branch and deployment target. Check the exact candidate, required CI, reviews, applicable owner acceptance and delivery authority. Respect branch protection and required human decisions, including agreed comprehension checkpoints or explicit waivers. A passing build alone gives no permission to merge.
- **Q28 C + D.** Match build, artifact, deployment, smoke tests, health checks and recovery to the actual deliverable. Report integration, deployment and observed target behavior separately. Check recovery options before delivery. Destructive actions, force pushes, rewriting shared history, discarding work, public releases and irreversible data changes require explicit approval.
- **Q29 D.** Keep routine notes brief. Review substantial features, releases, major incidents and recurring failures in depth. Xavier may initiate a retrospective at any time during work. The owner can request one at any time. This does not enable scheduling.
- **Q30 D.** Apply authorized project fixes where the problem arose, favoring regression tests and deterministic checks. For a reusable change to Xavier, prepare a separate proposal with sanitized evidence, cause, smallest change, trade-offs and a matched evaluation with controls. Obtain owner approval before changing Xavier and check the actual effect afterward.

## Learning and comprehension

Round 6 keeps engineering progress and the developer's learning progress separate. A completed feature or an explanation from Xavier cannot establish what the developer understands.

- **Q31 D + E, default D.** Recommend a [learning target](../../GLOSSARY.md) based on importance, risk, familiarity and the developer's goals. The developer can set a different target for a project, module or feature. The four levels cover explaining the outcome, tracing behavior, explaining design decisions and independently maintaining the code.
- **Q32 E.** Combine an architecture overview, a concrete execution trace, a change comparison and a debugging problem as appropriate. Cite the smallest useful set of real files, symbols, line ranges and tests. For example, start onboarding with the system and trace one input. For a defect, start with the symptom and work back through the failing path.
- **Q33 E, primarily B + C, optional D.** Ask the developer to make the key judgment first and wait for their attempt. Offer progressively more specific hints, then compare the reasoning with code and observed behavior. Answer simple questions directly. Offer pair programming for hands-on practice.
- **Q34 D + E.** In Learning Mode, pause at agreed learning checkpoints, including those the developer designates. In Dual Mode, continue authorized development while preparing the corresponding exercises. Neither mode bypasses a required owner decision.
- **Q35 E.** Provide a brief summary for routine work, a source-guided walkthrough for significant features, diagrams or interactive examples for difficult concepts and evidence-based interview cases for career projects. Tie material to the code version and flag relevant changes that make it stale.
- **Q36 H.** Match the understanding check to the target. Use explanation and prediction for behavior, trade-off questions for design, and diagnosis, change planning or regression test design for maintenance. Give feedback on the developer's work. Only the owner can confirm or explicitly waive required comprehension.
- **Q37 D + E.** Keep project-specific knowledge with the project, transferable concepts in the personal knowledge base, learning progress private and reusable Xavier changes in separate proposals. Allow project-specific formats, destinations and retention. Prepare reviewable material first and respect destination rules and permissions before writing elsewhere.
- **Q38 E.** Offer an optional private, cross-project record of engineering capabilities with suggested exercises and learning paths. Link assessments to actual answers, practice and engineering work. Leave unsupported levels unknown.

## Distribution, continuity and evaluation

Round 7 specifies how one skill can work in isolation and how the complete set should cooperate.

- **Q39 B.** Use `$xavier-pilot` as the new entry point. Preserve the existing `$xavier-engineering` recovery route and its read-only scope.
- **Q40 D.** Support a named skill, a natural-language request for Xavier, or a project workflow explicitly enabled by the owner within a specified scope. Installation, pasted commands and previous use cannot activate a workflow or grant permission.
- **Q41 D.** Skip an unavailable optional step, disclose use of a first-party basic procedure when appropriate, and preserve mandatory gaps. Prepare a neutral handoff for a missing independent reviewer. Missing target evidence stays unverified.
- **Q42 D.** Support manual copying, a local install helper and Essential, Learning, Advanced, Complete and Custom selections. Preview changes, detect conflicts and local edits, check versions and integrity, and require authorization for upgrades and restoration.
- **Q43 C.** Maintain shared guidance once, copy only the needed parts into each independent package and check for drift automatically.
- **Q44 D.** Combine current repository inspection, a lightweight status pointer and structured handoffs for consequential evidence. Reference committed versions and retain the minimum approved content needed to reconcile relevant uncommitted changes. Recheck authority on resumption.
- **Q45 D.** Continue routine authorized work. At decisions and transitions explain the evidence, alternatives, recommendation and next action in context. Provide a copyable prompt for continuation.
- **Q46 E.** Stage evaluation from offline checks and synthetic cases through isolated installation and behavior, matched whole-workflow comparisons, single-capability comparisons and personal validation. Retain failures, exclusions, rework, interventions, time and costs. Keep frozen studies intact and obtain separate grants for model trials and real-project use.

## After independent review

The owner accepted the findings on draft `759cd0a`, retained all 16 roles and requested a design revision and detailed planning. The seven interview rounds above remain the decision history. For the new suite, the following choices refine the earlier foundation.

- Keep the new entry and the existing verification name. Preserve the pinned planning-only route separately. Each role owns a distinct outcome and carries only the shared guidance it needs. A specialist can operate directly. Optional analyses add evidence without taking over basic engineering duties.
- Use Review for requirements, architecture, plans and code. Check independent coverage at task, package and combined feature scope. Delivery rechecks applicable owner decisions and grants, and reconciles unknown effects before retry or rollback.
- Verification checks original observations and artifact identity even without optional analysis or tooling. Preserve v2 replay. Distinguish manual assessment, attributed judgments and results recomputed by one compatible offline implementation. A design can be identified by its contents before Git exists.
- Limit the local helper to preview, checking, copying, backup and restoration. Check compatibility at invocation too. Record false verification claims independently of unauthorized actions. Keep historical evaluations intact.

The [implementation plan](../implementation-plan.md) proposes sequencing and evidence for review. **G3 is pending.** No package, installation, participant run, spending, external delivery or publication is authorized by this record.
