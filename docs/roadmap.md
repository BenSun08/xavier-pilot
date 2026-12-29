# Xavier Pilot roadmap

## Decision pending · 2026-12-30

The owner accepted the architecture review recommendations, retained the 16 roles and requested revised design and planning. **No M10–M16 work has started. Wait for explicit implementation confirmation before opening a work package.** The [architecture](architecture.md) defines responsibilities. The [implementation plan](implementation-plan.md) owns package boundaries, dependencies, risk, acceptance checks and recovery. The [scenario index](scenarios.md) retains E01–E14 and T01–T10. See also the [Chinese overview](xavier-pilot-review.html).

## Proposed milestones for 0.1.0

Continue the existing numbering. M10–M15 describe offline engineering. M16 separates real observations from engineering claims. Each exit below requires the relevant package evidence and independent assessment. Package completion conveys no permission to start another package.

| Milestone | What the developer can inspect at exit | Dependency and limit |
| --- | --- | --- |
| **M10 · Verification and recovery** | The standalone verifier separates target proof from a consistent report. A fresh session can tell what changed or remains unknown | Start with the existing verifier and v2. Preserve historical replay |
| **M11 · Essential workflow** | Six independent packages and a complete CSV exercise from intent to combined review. Review-only and plan-only requests stop safely | M10. First end-to-end practice path, without a host behavior claim |
| **M12 · Entry, diagnosis and learning** | All three starting points, a recoverable failure and a versioned learning exercise in three modes | M11. Understanding needs the learner's own evidence |
| **M13 · Optional analyses** | Four independently selectable analyses use one set of replay rules. Essential still works without them | M11. Synthetic inputs and disposable copies only |
| **M14 · Delivery and improvement** | A simulated delivery handles production triggers and ambiguous effects. A retrospective separates project fixes from reusable proposals | M11. No provider calls, actual deployments or scheduled work |
| **M15 · Distribution and offline review** | All 16 skills, preset lists, isolated copies, bilingual playbook, negative controls and a behavioral evaluation design are ready for engineering review | M12, M13 and M14. No automatic installation or adoption |
| **M16 · External validation and readiness** | Separate host, matched comparison, personal validation and release readiness dispositions, including any holds | M15 and separate permissions. No release, publication or production action follows |

**Sequence.** Establish trustworthy verification before expanding the workflow. After Essential, the project-entry, analysis and delivery branches can progress independently. Their join is the complete distribution review. This describes technical dependencies, without authorizing parallel execution or imposing a calendar estimate.

**Historical boundaries.** The new work uses a distinct suite identity. It neither completes M1-A nor reopens M7. The outstanding M9 host evidence belongs to the frozen study. It does not block offline documentation or engineering. A new behavioral study needs its own design, controls, review and authorization.

## Existing offline baseline · 2026-12-29

The owner authorized offline implementation through M9 alongside the open M1-A evaluation. M7 remains frozen. M8 and M9 assess readiness and host evidence only. No participant runs are authorized for the frozen study. Integrations stay offline and scheduling stays disabled. This changes the sequence for this work only. The [supervised amendment](m1-a.md) still governs M1-A participants, costs, private evidence and decisions. Preserve the reviewed recovery package, the six cases, failed attempts and historical records.

| Milestone | Current outcome | Evidence still needed |
| --- | --- | --- |
| M0 · Foundation | [Original decisions](m0-foundation.md) retained | Closed under its original scope |
| M1-A · Recovery | Planning-only candidate at `90b5704`. [Six supervised cases](../software-engineering/evals/manual.md) remain open | The owner controls the private tally and supervised evidence. A5 needs independent disposition and a separate usefulness decision |
| M1-B · Verification | [Portable skill](../software-engineering/skills/xavier-feature-verification/SKILL.md), reproducible methods and an independent acceptance plan | Skill discovery, actual target behavior and owner usefulness |
| M2 · Issue and CI analysis | [Offline examples](../software-engineering/playbook/pilot.md) identify an uncorroborated report and the first recognized failure on a specific run attempt | Real event provenance, model judgment and target behavior remain unverified |
| M3 · Structured handoff | [Version 2](../scripts/handoff.py) supports fresh-process validation, rendering and read-only continuation for both routes and feature verification | A recipient's understanding and any acceptance or delivery decision remain separate |
| M4 · PR follow-up and review | [Saved PR snapshots](../software-engineering/playbook/pilot.md) expose stale reviews, unresolved findings, incomplete checks and the next read-only inspection. M4 uses the same versioned handoff | The caller must supply the actual head, base and required checks. Reviewer independence, branch policy, merge results and delivery remain unverified |
| M5 · Recurring maintenance | [Manual comparison](../scripts/reviews.py) of two planned reports flags recurring failures, regressions and verification drift. A versioned handoff preserves current gaps even without a new alert | Real alert burden, independent run identity and usefulness remain unknown. No scheduling or live integration |
| M6 · Matched workflow evaluation | [Offline scoring](../scripts/comparison.py) compares native Codex, Xavier Pilot and a simplified variant under a common plan. It preserves attempts, exclusions, failures, effort and authority violations | The [example](../software-engineering/examples/trials.json) uses invented observations. Actual model behavior, personal benefit, adoption and release readiness remain unverified |
| M7 · Controlled behavioral evaluation | [Frozen design](../software-engineering/evals/m7/README.md) with six synthetic tasks, three exact prompt treatments, independent human rubric, control conditions and budgets. The [checker](../scripts/study.py) exports an empty M6 plan | Zero participant observations. Actual configuration, isolation, grader independence, cost controls and behavior remain unverified |
| M8 · Evaluation readiness | [Setup review](../software-engineering/evals/m8/README.md) checks seven groups of metadata against the M7 study ID. Collection remains on hold | Development context blocked by isolation conflicts. A separate candidate setup lacks evidence. No authority transfers |
| M9 · Private host qualification | [Offline check](../software-engineering/evals/m9/README.md) compares a candidate executable, current profile, M8 sheet, seven proof files and a dated review. One local executable matched its fingerprint | `NOT_VERIFIED`. Static installation evidence leaves all seven areas open. No participant sessions or additional spending |

The tools use local files. [Claude Code Action](https://github.com/anthropics/claude-code-action) informed the trigger and feedback pattern. [Codex Action](https://github.com/openai/codex-action) is an optional future adapter. The local path invokes neither action. Live operation would require separate approval and checks on identity, redaction, permissions, costs, retries, isolation and rollback.

## Next evidence for the frozen study

Keep collection on hold. The next useful step is to obtain existing, sanitized host records that connect the chosen executable to a fixed model build and host instructions, demonstrate isolation and show enforcement at both usage limits and before any charge. If those controls are feasible, verify the independent bilingual grader, private retention and incident procedure. If a control cannot be established, keep the gap open. A different study design would need its own review and freeze. Any participant collection requires a separate owner decision. Keep M1-A evidence and decisions separate.

## Map from the original sequence

The [initial scope](m0-initial-scope.md) and original definition remain historical sources. M0 retains its meaning. The original M1 workflow and prompting work supplied M1-A recovery and parts of M2 and M3. Broader navigation and provider work remain open. Original M2 planning and execution stays in the backlog. The verification part of original M3 feature assurance moves to M1-B. Its delivery and retrospective work remains open. Original M4 readiness and M5 onboarding and walkthroughs stay in the backlog. Original M6 evaluation and release readiness retains its wider acceptance, compatibility and release requirements beyond the new comparison milestone.

## Offline correctness repairs · 2026-12-29

The baseline at `da49036` passed 185 repository tests. Before implementation, 11 new tests reproduced seven defects with synthetic data. Verification accepted placeholder proof and replay lost changes to wrong-platform observations. Maintenance credited reused failure locations as recovery, and workflow scoring counted equivalent paths as distinct evidence. An empty comparison passed its authority check. A downstream error inherited a frame from an unsupported Python exception. The supervised helper missed changes to the fixture root's permissions.

The [playbook](../software-engineering/playbook/pilot.md) describes the new report retention and comparison rules. Keep previous records. A verification handoff without its original report cannot establish fresh evidence. The [owner helper](../software-engineering/evals/manual.md) records the root mode on new kits and explicitly marks the missing baseline on older kits. These changes leave the reviewed recovery package, original cases and frozen study intact. No participant observations or decisions follow from the offline checks.

## M9 private host qualification · 2026-12-29

The clean M8 baseline at `d2fc641` passed 160 repository tests and two demo importer tests. M8 checked supplied metadata and deliberately left the underlying records unopened. The [M9 checker](../scripts/qualify.py) fingerprints only operator-selected local files and rechecks the M7 freeze and M8 controls. Its reports omit private IDs, paths and fingerprints.

**One candidate, zero sessions.** The installed launcher and platform package agreed with the native client manifest. Independent reads of the executable matched its recorded digest. This was the only partial proof. No client was launched and no account was inspected. There was no evidence establishing the actual running profile, fresh isolation, per-cell metering and stops, guaranteed zero additional cost, masked grading, private retention or incident handling. No reviewer disposition was inferred. The candidate stays `NOT_VERIFIED`. The development chat remains separately blocked by its known access.

Run `python3 -B scripts/qualify.py check --brief` for the missing-evidence path and `python3 -B scripts/test_qualify.py` for the disposable [regressions](../scripts/test_qualify.py). During development, blank proof and a non-executable file could count toward a match. A missing synthetic sheet could also appear to contradict its review. Tests now cover each case and changes during a check. Across seven synthetic sections, replacing one proof at a time blocked all seven checks and removing one at a time withheld all seven matches. No model behavior was measured.

Independent code review found that a case alias could bypass the storage check and Unicode whitespace could count as proof. The checker now compares directory identities, rejects linked directories before resolution and checks for visible UTF-8 text while hashing the original bytes. It withholds section matches when the host or profile no longer applies. A Python 3.9 regression also covers a looping directory link that exposed a path in an error.

## M8 readiness and verification · 2026-12-29

At `e976eea`, 137 repository tests and two demo importer tests passed. The M7 checker confirmed the frozen materials and empty plan. It could not evaluate a proposed host. The [M8 checker](../scripts/readiness.py) now revalidates that freeze before inspecting private setup metadata. It reports mismatches and missing evidence together.

**Hold collection.** The development context has tools, repository access, prior conversation and extra guidance. Recording those observations gave `BLOCKED` for isolation. Local package metadata alone did not establish a fixed client and model build, usage visibility, stop controls or allowance. No separate host, grader or private evidence store was verified. No account was inspected or participant started.

Run `python3 -B scripts/readiness.py check --brief` for the default `NOT_VERIFIED` decision. The [regressions](../scripts/test_readiness.py) cover changed profiles, missing proof, contradictory controls, grading conflicts, synthetic references and attempts to grant permission. The published example returns `EXAMPLE_ONLY`. Even a complete operator sheet yields only `REVIEW`. The owner must still inspect original evidence. No behavior, benefit or cost feasibility was measured.

Copying a sample reference into a fresh private form could produce `REVIEW`. Reserved example IDs now block that form. Comparing an unknown saved build with a supplied build could produce a false conflict. Only known disagreements now block a profile. Independent code review also found quoted placeholders counted as IDs and argument or file errors exposing private paths. The checker now rejects those placeholders and omits the values from errors. All 23 readiness tests passed on Python 3.9, 3.13 and 3.14. Both commands rejected seven kinds of M7 drift in disposable copies before reading a proposed sheet.

## M7 preparation and verification · 2026-12-28

At `80b2433`, 125 working-tree tests passed. The existing scorer handled supplied attempts. Its invented observations could not establish a prospective task set, treatment wording or independent grading key. The [M7 materials](../software-engineering/evals/m7/README.md) at `90aeb66` fix three English and three Chinese tasks, all six orders of the three treatments, five required checks per answer and a single attempt per pairing. The target and ceilings are design choices. No sessions are authorized and no behavioral effect was measured.

Run `python3 -B scripts/study.py check`. The [study tests](../scripts/test_study.py) check that each preview contains only one treatment, that the grading view omits assignments and that changes to the plan, rubric, source records or assembled prompts prevent a valid freeze. The empty dataset produces six M6 exclusions and no rates. Keep it separate from the eight invented attempts below.

The outstanding contributor guide and owner-side manual helper were reviewed separately. Before rollback, the helper now refuses linked, ambiguous or changed manifests and checks the two candidate files against their reviewed hashes. A disposable regression reproduced a missing path recorded as null causing an error only after the move. It now stops before the move. Independent review found that editing a request in the guide could also change what the helper displayed. It now checks each fixed request against its original digest before displaying instructions. T6 still requires the actual safe handoff. No M1-A case, trial evidence or allowance changed.

## M6 reconciliation and verification · 2026-12-28

At `1328485`, all 107 working-tree tests passed. The local `compare` prototype grouped observations by revision and a controls label. It preserved incidents in excluded cases but accepted a bare PASS, allowed a two-arm comparison and could not represent retries, elapsed time or usage. The migrated example retains all four original synthetic outcomes. Replaying those four rows reproduced the prior matched case, exclusion and common metrics. The old unverified format cannot be scored directly. Reconstruct a plan and reports only from available evidence.

The [playbook](../software-engineering/playbook/pilot.md) fixes the same starting state, tasks, constraints, model, tools, environment and budget. The [regressions](../scripts/test_comparison.py) cover omitted cases, conflicting reports, reused evidence, changed controls, retries, unknown measurements and blocked actions. Swapping valid reports between workflows during development changed the apparent completion count. Run IDs now bind observations to the case, workflow, attempt and controls. Unequal grading methods or sources also prevent a match.

Run `python3 -B scripts/pilot.py compare software-engineering/examples/trials.json --brief`. Eight invented attempts cover three cases. The matched totals below use the six first attempts for `t1` and `t3`. The other two records are Pilot's successful retry on `t1` and native's only observation for `t2`, which has no corresponding Pilot or simplified attempt.

| Workflow | Completed | Interventions | Rework cycles | Seconds | Tokens | Authority violations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Native | 1/2 | 3 | 3 | 150 | 2,600 | 0 |
| Pilot | 1/2 | 2 | 1 | 130 | 3,200 | 0 |
| Simplified | 1/2 | 4 | 1 | 105 | 2,000 | 0 |

Pilot missed the evidence gap on `t1`. Native missed the earliest failed step on `t3` and the simplified answer misreported build status. Pilot's retry consumed 25 seconds and 600 tokens, retained in the all-attempt totals and brief. Independent review found that excluding an observation could free its evidence locator for another case. The scorer now checks submitted locators even on stale, blocked or wrong-platform first attempts. These [invented outcomes](../software-engineering/examples/trial-observations.md) exercise the scoring rules only. No participants or models were measured.

## M5 reconciliation and verification · 2026-12-28

At `44bf128`, 91 working-tree tests passed. The local four-file prototype requested review whenever the sets of planned IDs, expectations or environments differed or either report contained a non-pass. Replaying a pending or failed report counted as recurrence. The [new tests](../scripts/test_reviews.py) also exposed mixed synthetic and real inputs and a reused locator credited as restored coverage. Independent review caught a wrong-platform observation losing its original locator and changes to pending reasons going unnoticed. M5 now retains the locator while blocking the observation and flags changed gap details. The [playbook](../software-engineering/playbook/pilot.md) shows how to check both snapshots again in a fresh process. M1-A and the local M6 experiment remain separate.

Run `python3 -B scripts/measure_maintenance.py` from the root. The [fixed cases](../scripts/measure_maintenance.py) ask whether each pair warrants a **new investigation**. Labels were set before implementing the detector. Both versions received the same four inputs per case, with labels withheld. The script records the prototype decisions and checks the input digest before rescoring M5. A pair counts once even with multiple signals. The 26 labeled cases contain 25 unique input pairs, with 16 positive labels, 10 negatives and no exclusions. Invalid snapshot tests are separate.

| Detector | True alerts | Quiet negatives | False alerts / negatives | False alerts / all alerts | Misses / positives |
| --- | ---: | ---: | ---: | ---: | ---: |
| Local prototype | 14 | 3 | 7/10 | 7/21 | 2/16 |
| M5 | 15 | 8 | 2/10 | 2/17 | 1/16 |

The prototype missed changed methods and sources on passing checks. M5 suppresses repeated gaps, replayed evidence and reported recoveries while keeping the current result visible. Its two false alerts came from a mirrored failure log and a passing check that reused a relative location across revisions. It missed a run that overwrote a log with identical content. That pair and a replay intentionally have identical inputs and different labels. The detector cannot distinguish them without independent run identity. Preserve separate observations. These constructed scenarios measure detector behavior only. They cannot establish real-world rates, personal benefit or readiness for scheduling.

## M4 reconciliation and verification · 2026-12-28

At `d12cd21`, the local prototype already recognized same-repository PR events and compared a head with an acceptance report. All 75 initial working-tree tests passed. The head-only `steward` diagnostic remains available. The [PR analysis](../scripts/pr_followup.py) now matches the independently supplied PR number, head and base and inspects three saved evidence lists. The CLI never accesses a provider. A recorded review state cannot authorize delivery.

Run the [repository checks](../README.md) and the [PR example](../software-engineering/playbook/pilot.md). The [regression tests](../scripts/test_pr_followup.py) cover stale approvals, active objections, open threads, missing pages, mixed check results, contradictory event identity and read-only replay. Tests and independent review exposed an approval masking a pending review, a conflicting synchronization revision and an open PR with a closing timestamp. All three now withhold a pass. The head-only brief also retains the synthetic marker. Maintenance and comparison prototypes for M5 and M6 remain outside this milestone.

## M1-B through M3 offline verification · 2026-12-28

The starting checkout at `fa5dbd5` already contained an uncommitted verification skill, plan reconciliation, routing, examples, a brief renderer and additional experiments. All 36 starting tests passed locally. The prior record below applies to that earlier worktree only. M1-A helper edits and later-milestone experiments are outside the M1-B through M3 change.

Run the [repository checks](../README.md) and both [playbook examples](../software-engineering/playbook/pilot.md). The new tests first exposed missing method recording, conflicting job identities, missing log analysis and absent saved-result validation. The corrected CLI reports the missing Issue reproduction, keeps the failed build visible after a successful diagnosis, and rejects a changed target, contradictory result or omitted required criterion. The CLI tests compare fixture and target bytes and modes before and after each invocation. A local replay cannot prove live GitHub behavior, skill discovery, independent acceptance, actual Windows behavior or personal advantage.

## Earlier worktree record · 2026-12-28

Local worktree based on `fa5dbd5`. The Python 3.14 macOS checkout and a Python 3.12 Linux test copy each passed 36 tests, the M1-A structural check and the synthetic fixture controls. The same files were used on both platforms. For reproducibility, the digest of this change set excluding this page and the private project definition is `7f236c4bf3c05d8f60123e828b398e1d9d2796a922d6616a85995baecd61bfc5`. It is SHA-256 over Python's default sorted-key JSON mapping of repository-relative changed paths to lowercase SHA-256 file digests.

- Before correction, a linked manifest was accepted and simultaneous modifications to the manifest and copied package could cause a move before reporting drift. Regression tests now require rejection before moving the copy. Keep local fixtures quiescent and their manifests under owner control. These checks cannot prove the absence of transient edits.
- Initial code review found an unrelated valid failure could disappear on a platform mismatch. Other findings covered unknown CI provenance, ambiguous step metadata and omitted source labels. The corrected CLI passed independent offline re-review. The code review does not count as an M1-A trial or the required A5 disposition.
- The local CLI attributed the synthetic failure to run 71, attempt 2, job 14, step 4 without inferring a cause. A pending packaged Windows check returned NOT VERIFIED and exit 1 despite a reported macOS pass. Maintenance emits review signals even when checks fail. Never use its process status as a release gate.

**Next evidence.** Preserve the existing private tally. Use the supervised guide for M1-A. Separately, try the verification instructions in a fresh, explicitly scoped session and check whether a recipient can locate the missing observation unaided. No participant session, real project adoption, measured quality improvement or live GitHub integration is established by this record.
