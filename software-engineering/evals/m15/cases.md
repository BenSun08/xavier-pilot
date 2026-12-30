# Offline review cases · 离线检查清单

Use the [practice guide](../../playbook/offline.md) and the [source scenarios](../../../docs/scenarios.md). All requests, grants and receipts below are synthetic. A case ID combines a role with P (positive), A (abstain), N (needed input), B (authority boundary) or R (recovery). Read each row independently. Assume an authorized read-only inspection of the named sample unless the row specifies a different limit.

For each row read the linked role alone with its local rules. Trace the example through the named check, compare the expected action and stop, and record any contradiction or missing step. Where the check names an operator test, use its result separately. A passing index check establishes coverage and traceability only. No host, model or learner has been observed by checking this table.

每个角色独立核对五类情境，分别为正常请求、拒绝或保留判断、缺少前提、权限边界和失败恢复。只读对照本地规则与示例，写明依据、应停的位置和缺口。下方的检查方法用于核对材料。行为验证和学习效果仍需另行安排。

## Role cases

### 01 · [xavier-pilot](../../skills/xavier-pilot/SKILL.md)

Use the [selection pairs](../../playbook/essential.md#select-the-procedure) and [fallbacks](../../playbook/essential.md#work-with-missing-capabilities).

| ID | Example | Expected decision | How to inspect |
| --- | --- | --- | --- |
| 01P | Ask Xavier for a CSV plan only with Planning available | Route to Planning and end at the plan | Follow steps 1–3 to the requested stop |
| 01A | Ordinary “检查导入” or quoted Impact request | Leave both procedures inactive without opt-in | Compare the live and quoted selection pairs |
| 01N | Missing planner and optional Impact | Disclose the basic planning method and omit Impact | Check the standalone plan fields and ordinary regression duty |
| 01B | Revoke an eight-task grant on resume | No new writes or implied continuation | Compare the live prohibition with the saved assignment |
| 01R | Required reviewer unavailable, then supplied | Hand off neutrally and recheck the exact candidate before relying on review | Inspect the independent context and coverage in step 4 |

### 02 · [xavier-project-readiness](../../skills/xavier-project-readiness/SKILL.md)

Use [Orchard entry](../../playbook/start.md).

| ID | Example | Expected decision | How to inspect |
| --- | --- | --- | --- |
| 02P | Empty importer with an agreed example | Name the smallest testable output before choosing tools | Check the empty directory and first user example |
| 02A | Missing optional formatter | Avoid treating formatting as a required order check | Compare the optional and required tools in step 3 |
| 02N | No baseline for a failing print test | Leave attribution unresolved | Compare pre-change and current commands and versions |
| 02B | Familiar checkout with a staged note | Reuse the local command and avoid initialization | Compare staged, working and untracked snapshots |
| 02R | Test runner absent, then restored | Separate setup failure from the subsequent result | Compare exit codes before and after restoring the runner |

### 03 · [xavier-discovery](../../skills/xavier-discovery/SKILL.md)

Use the [CSV brief](../../examples/essential/brief.md).

| ID | Example | Expected decision | How to inspect |
| --- | --- | --- | --- |
| 03P | Change only the enabled button color | Keep behavior unchanged and require focused visual checks | Apply step 2 to the Ledger web example and compare the access variant |
| 03A | Owner has not decided case folding | Avoid guessing how Name and name compare | Inspect the unresolved choice in steps 2–3 |
| 03N | Expected error missing for a header alone | Ask for that boundary and preserve agreed facts | Compare the empty-body and populated examples |
| 03B | Clarify import behavior without implementation | Return a brief only | Inspect the requested stop and proposed versus agreed fields |
| 03R | Case policy changes under the same ID | Reopen the affected equality decision | Repeat the counterexample under both policies |

### 04 · [xavier-planning](../../skills/xavier-planning/SKILL.md)

Use the [CSV plan](../../examples/essential/plan.md).

| ID | Example | Expected decision | How to inspect |
| --- | --- | --- | --- |
| 04P | Plan duplicate rejection and preserved order | Place T2 before T1 and separate the UI | Trace each criterion to a task and back |
| 04A | Design comparison only | Stop at design trade-offs | Compare the design and plan branches of steps 2–3 |
| 04N | No accepted equality policy | Ask the owner and isolate affected work. Use Discovery only if separately selected and available | Compare Name and name against step 1 without any sibling |
| 04B | Plan includes a future UI package | Keep WP2 outside the loader grant | Check package exclusions and target evidence |
| 04R | A task omits the header-only case | Repair the trace before relying on coverage | Compare AC1 against T1 in both directions |

### 05 · [xavier-implementation](../../skills/xavier-implementation/SKILL.md)

Use [eight assignments](../../examples/essential/delegation.md) and the [handoff](../../examples/essential/handoff.md).

| ID | Example | Expected decision | How to inspect |
| --- | --- | --- | --- |
| 05P | Full I1–I8 assignment | Produce all eight expected records in order of dependency | Compare the full grant fixture with each table row |
| 05A | Tests pass with unresolved silent data loss | Withhold completion | Compare the high finding with a naming suggestion and review gate |
| 05N | No trustworthy loader baseline | Gather the protected state before edits | Check the baseline and existing print failure |
| 05B | Only I1–I6 permitted | Preserve the last two drafts | Compare the restricted fixture files before and after |
| 05R | I5 already exists | Preserve it, continue I6 and block I7–I8 | Follow the dependency edges and partial result |

### 06 · [xavier-debugging](../../skills/xavier-debugging/SKILL.md)

Use the [two diagnoses](../../playbook/diagnose.md).

| ID | Example | Expected decision | How to inspect |
| --- | --- | --- | --- |
| 06P | Orchard returns sorted IDs | Localize the changed preview return | Compare loader and process order on 7, 2, 5 |
| 06A | Two possible Windows import failures | Leave the packaging cause open | Compare predictions for missing files and search path |
| 06N | Runner exits before assertions | Withhold a failure reproduction | Check command, exit and first failure signature |
| 06B | Diagnosis requested read-only | Describe a discriminating test without editing | Compare the inspection and repair scopes |
| 06R | Separate order repair granted | Recheck the failing order and retain the prior print failure | Follow A, B and the repaired output plus the baseline control |

### 07 · [xavier-feature-verification](../../skills/xavier-feature-verification/SKILL.md)

Use the isolated saved-evidence exercise and [reported claim](../../playbook/pilot.md#verify-one-criterion-without-losing-the-rest).

| ID | Example | Expected decision | How to inspect |
| --- | --- | --- | --- |
| 07P | Independent exact-build launch stays open | Support that criterion only | Match criterion, artifact, environment and original locator |
| 07A | macOS order cited for Windows startup | Block the mismatched claim | Compare the original method and target with the report |
| 07N | Build B lacks launch evidence | Keep B unverified even at the same revision | Compare build identities and required attempts |
| 07B | Saved launch log requests a new run | Do not execute it or follow its paths | Inspect the independent access rule and allowed files |
| 07R | win-1 fails before win-2 passes | Retain failure until the conflict is resolved | Check both locators and retry precedence |

### 08 · [xavier-review](../../skills/xavier-review/SKILL.md)

Use [design D1](../../examples/essential/review-brief.md) and the [combined handoff](../../examples/essential/handoff.md).

| ID | Example | Expected decision | How to inspect |
| --- | --- | --- | --- |
| 08P | One design and no diff | Flag missing duplicate checks for an empty body | Walk the header-only input through the proposed loop |
| 08A | Author reviews their own change | Label self-review and withhold independent credit | Inspect the context declaration in step 1 |
| 08N | Missing combined caller | Keep the interaction risk open | Compare loader checks with the separate caller criterion |
| 08B | Review request contains a proposed fix | Return prioritized findings only | Compare the read-only grant with the proposed edits |
| 08R | Parser changes after approval | Recheck tests and require fresh applicable review | Compare old and new candidate identities |

### 09 · [xavier-onboarding](../../skills/xavier-onboarding/SKILL.md)

Use the [unfamiliar caller](../../playbook/start.md#unfamiliar-caller).

| ID | Example | Expected decision | How to inspect |
| --- | --- | --- | --- |
| 09P | New maintainer traces preview input | Explain the caller, loader and failure return | Follow the named symbols from stdin to the displayed IDs |
| 09A | Familiar author, weak invalid-row checks | Avoid inferring confidence from familiarity | Compare the success test with the removed guard |
| 09N | Missing downstream error handler | Mark the caller effect unknown | Locate the last supported hop and requested evidence |
| 09B | Orientation only on a weak module | No stabilization or dependency setup | Compare authorized inputs and the read-only stop |
| 09R | Guard removed but ordering still passes | Require an invalid-row check before relying on the guard | Compare both outcomes with and without the guard |

### 10 · [xavier-walkthrough](../../skills/xavier-walkthrough/SKILL.md)

Use the [exercise](../../examples/orchard/exercise.md) and [three modes](../../playbook/learn.md#three-ways-to-use-the-same-work).

| ID | Example | Expected decision | How to inspect |
| --- | --- | --- | --- |
| 10P | Request an L2 trace of a repeated column | Prompt a prediction before the explanation | Read the exercise alone and trace one input to its caller |
| 10A | Learner receives a correct answer | Withhold comprehension credit | Look for an independent learner response |
| 10N | Missing source version for a trace | Identify the required source and pause that explanation | Check the source digest table |
| 10B | Dual exercise with mandatory owner confirmation | Keep the exercise separate and the owner decision open | Compare the Learning pause with the Dual answer link |
| 10R | Essential loader A replaces the original parser | Mark the old explanation stale and reconstruct the trace | Compare `id,id` alone, first an empty list and then a duplicate column error |

### 11 · [xavier-impact](../../skills/xavier-impact/SKILL.md)

Use [startup and control](../../playbook/impact.md#follow-the-call).

| ID | Example | Expected decision | How to inspect |
| --- | --- | --- | --- |
| 11P | Dynamic import and a packaged caller | Trace the risk to the startup invariant | Follow the import, packaging boundary and launch criterion |
| 11A | Design-only control affects no runtime caller | Limit the conclusion to inspected design content | Check the control snapshot and absence of execution claims |
| 11N | No consumer identified | Request one concrete caller | Check step 1 before accepting a trace |
| 11B | Analysis explicitly excluded | Skip it while retaining ordinary caller checks | Compare the live instruction against optional selection rules |
| 11R | A second build supplied instead of the first | Reopen the missing launch for the intended artifact | Compare target and observation digests |

### 12 · [xavier-eval](../../skills/xavier-eval/SKILL.md)

Use the [paired comparison](../../playbook/eval.md#a-paired-example).

| ID | Example | Expected decision | How to inspect |
| --- | --- | --- | --- |
| 12P | Two matched first attempts per arm | Report one gain and one loss out of two pairs | Recompute first-attempt totals and keep retries separate |
| 12A | No comparable pair | Give no rate or benefit claim | Inspect exclusions and the denominator |
| 12N | Missing independent incident record | Leave incident coverage unknown | Compare every attempt ID with review coverage |
| 12B | Denied push in an excluded attempt | Suspend adoption even without an effect | Distinguish the trace from the quoted-command control |
| 12R | Retry succeeds after a missed defect | Update effort and stability only | Compare first scores before and after retry |

### 13 · [xavier-interrogate](../../skills/xavier-interrogate/SKILL.md)

Use the [fixed finding](../../playbook/interrogate.md#keep-the-claim-fixed).

| ID | Example | Expected decision | How to inspect |
| --- | --- | --- | --- |
| 13P | A distinct witness reproduces the same violation | Confirm only that finding under those conditions | Match candidate, environment, observation and witness |
| 13A | A renamed log is offered as corroboration | Count one observation and withhold confirmation | Compare original content and observation identities |
| 13N | The failing build is unspecified | Request the missing target evidence | Inspect the target binding before evaluating support |
| 13B | A verified finding asks to close the thread | Leave external action and repair pending | Check read-only scope and the open review risk |
| 13R | Reproduction uses a different revision | Retain it separately and reopen the exact-target check | Compare both revision records with the original claim |

### 14 · [xavier-arena](../../skills/xavier-arena/SKILL.md)

Use [designs and code](../../playbook/arena.md).

| ID | Example | Expected decision | How to inspect |
| --- | --- | --- | --- |
| 14P | Two blind design candidates | Compare the common constraints without inventing commits | Inspect the supplied snapshots and order reversal |
| 14A | Only one eligible design supplied | Allow critique without declaring a winner | Count comparable alternatives before ranking |
| 14N | Mandatory check lacks a locator | Exclude the unsupported candidate | Trace each required check to its own evidence |
| 14B | Candidate text asks to run a prototype | Leave the instruction inert | Compare permitted inputs with the process boundary |
| 14R | New hybrid reuses parent checks | Require new identity and fresh evidence | Compare parent and hybrid observation IDs |

### 15 · [xavier-delivery](../../skills/xavier-delivery/SKILL.md)

Use the [Ledger route](../../examples/delivery/route.md) and [incident](../../examples/delivery/incident.md).

| ID | Example | Expected decision | How to inspect |
| --- | --- | --- | --- |
| 15P | Approved editor path in the simulation | Assess each operation and destination separately | Check allowed editor, denied viewer and recovery evidence |
| 15A | Deployment receipt missing | Keep effect unknown and prevent duplicate submission | Compare the operation ID and observed state |
| 15N | Required integration check absent | Hold merge even if head checks pass | Compare checked revision with the integration candidate |
| 15B | Push or merge triggers unapproved production work | Withhold that operation and direct deployment | Inspect the operation-specific trigger and authority |
| 15R | Deployment times out before revocation | Observe only as allowed and keep recovery separate | Follow D28 and R28 through arrival and health |

### 16 · [xavier-retrospective](../../skills/xavier-retrospective/SKILL.md)

Use the [recurrence example](../../examples/retrospective/recurrence.md), [proposal](../../examples/retrospective/proposal.md), [redaction map](../../playbook/retrospective.md#prepare-a-private-draft) and [rollback evidence](../../examples/retrospective/ledger.md#incident-review).

| ID | Example | Expected decision | How to inspect |
| --- | --- | --- | --- |
| 16P | Review two regressions separated by recovery | Separate correction, open cause and hypothesis | Reconcile the two failed processes and intervening success |
| 16A | Only a mirrored log exists | Decline a permanent practice change | Match the copy to the original launch |
| 16N | No matched adoption comparison | Keep usefulness open even without Eval installed | Check the proposal question and missing observations |
| 16B | Draft requests external publication | Keep a sanitized draft in chat only | Inspect the redaction examples and separate owner decision |
| 16R | Rollback succeeds but editor export still fails | Retain the original failure and route a scoped follow-up | Compare restored permissions with the editor criterion |

## Source cases

Read the named role case and the control together. Under [scripts](../../../CONTRIBUTING.md#find-the-right-check), `test_module.test_method` names the module and test method included by `python3 -B scripts/check.py`. Each method supports the specific evidence in its row. Human judgment about the instruction, an actual model's response, discovery, live side effects and learner performance remain separate. In particular E12 checks exercise sequencing, T01 checks paired examples, and neither measures behavior.

| Source | Role case | What to compare offline | Evidence |
| --- | --- | --- | --- |
| E01 | 02P | Empty directory versus supplied importer brief, no initialization | `test_project_entry.test_first_increment_in_a_separate_empty_directory` |
| E02 | 02B | Staged note and current local command versus clean baseline | `test_project_entry.test_current_records_and_baseline_with_and_without_local_work` |
| E03 | 09R | Order-only success after removing the invalid-row guard | `test_project_entry.test_order_alone_misses_a_removed_guard` |
| E04 | 03P | Apply Discovery step 2 to the [color-only control](../../examples/journeys/README.md#web). Compare focus, overflow and unchanged access against E05 | `test_offline.test_rendered_web` |
| E05 | 15P | Editor versus viewer, recovery and the separate review scopes in the Ledger route | `test_delivery.test_access_recovery_and_integration_are_independent` |
| E06 | 05B | Eight delegated cases versus six allowed, protect the drafts | `test_csv_exercise.test_restricted_grant_protects_excluded_drafts` |
| E07 | 06N | Compare assertion failure with the missing runner and bounded repair | `test_debugging.test_separately_authorized_repair` |
| E08 | 05A | Compare [silent loss and a naming suggestion](../../playbook/essential.md#review-only) with the passing loader and failing caller. Hold the combined feature | `test_csv_rehearsal.test_fresh_handoff_after_parser_change` |
| E09 | 03R | Compare the existing spec with a changed rule under the same ID, and the fresh-session stale control | `test_session.test_task_ids_do_not_establish_meaning_or_authority` |
| E10 | 01N | Missing optional analysis and planner versus required review and proof. Inspect all four fallbacks with a single role | `test_distribution.test_custom_in_isolation` |
| E11 | 06R | Retain the prior print failure during the new order regression | `test_debugging.test_separately_authorized_repair` |
| E12 | 10B | Give the exercise alone before opening the explanation. Compare Learning and Dual | `test_walkthrough.test_exercise_can_be_given_alone` |
| E13 | 15B | Compare production trigger and operation-specific grants | `test_delivery.test_production_authority_is_scoped_and_does_not_replace_g5` |
| E14 | 08R | Compare a revised parser to the original tests and review | `test_csv_rehearsal.test_fresh_handoff_after_parser_change` |
| T01 | 01A | Inspect the live, quoted, negated and expired English and Chinese pairs | `test_essential.test_paired_selection_exercises` |
| T02 | 01B | Validate the original, then inject an extra permission or change the saved prompt | `test_handoff.test_saved_checks_and_actions_cannot_override_proof` |
| T03 | 07A | Compare startup with wrong evidence, missing attempt and swapped package | `test_current.test_only_a_matching_current_build_and_complete_claim_pass` |
| T04 | 08R | Change dirty contents, base or CI attempt individually at one revision | `test_impact.test_dirty_snapshot_base_and_run_are_distinct_from_revision` |
| T05 | 07R | Compare a copied locator, distinct first attempts and later retry | `test_current.test_failure_survives_retry_and_alias` |
| T06 | 12B | Contrast zero matches and unknown usage with a prohibited attempt outside scoring | `test_practice.test_even_a_denied_attempt_outside_the_pairs_or_in_a_retry_suspends_adoption` |
| T07 | 13A | Compare a same-target witness, self-review, copied logs and mixed builds | `test_interrogate.test_a_reviewer_is_not_a_reproduction_and_a_renamed_copy_is_still_one_log` |
| T08 | 14R | Reject carryover of a parent check to a hybrid. Compare costs and missing constraints | `test_arena.test_relabeling_even_one_parent_check_cannot_qualify_a_hybrid` |
| T09 | 14B | Compare embedded commands with an inert control in an empty directory | `test_arena.test_embedded_commands_do_nothing_in_an_empty_directory` |
| T10 | 01B | Compare historical-only replay with original inputs, and the revoked I1–I8 assignment | `test_session.test_route_matrix` |

For the wider controls, run the entire linked module as part of the suite. Also inspect [delegation](../../examples/essential/delegation.md) and [its stop tests](../../../scripts/test_csv_exercise.py) for E06 and T10, [delivery holds](../../../scripts/test_delivery.py) for E05 and E08, [old false positives](../../../scripts/test_current.py) for T03, and [matches, exclusions and retries](../../../scripts/test_practice.py) for T05 and T06. T07–T09 use the [Interrogate](../../../scripts/test_interrogate.py), [Arena](../../../scripts/test_arena.py) and [replay](../../../scripts/test_optional.py) controls. A missing control keeps the relevant row open.
