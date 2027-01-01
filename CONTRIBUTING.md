# Contributing to Xavier Pilot

Use the [roadmap](docs/roadmap.md#current-decision) for current scope. The procedure below applies to people and agents maintaining this repository. The offline tools only analyze supplied files. They never operate a remote, install skills or schedule work.

## Start or resume

1. Read the live request and applicable instructions. Inspect `git status --short --branch`, `git diff`, `git diff --cached`, the current commit and the intended base. Check for unpublished ancestors as well as unrelated local work. Keep a review, preview or planning request read-only.
2. Identify the smallest observable outcome, constraints, affected paths, likely regression and evidence needed. For a planned package, check its **Needs**, task suffixes, risk and acceptance criteria against the owner’s grant and the [plan revision](docs/implementation-plan.md#how-to-use-this-plan). A missing grant blocks only the affected work.
3. For implementation, use a focused branch from the intended base. Record a baseline before edits. Distinguish a failing requirement from an environment problem or unrelated failure. Keep evidence synthetic and private records outside the checkout.
4. Work through eligible tasks in dependency order. At each boundary compare the result with the original criteria. Continue to the next package only if already authorized and its prerequisites hold. A change in intent, permission or material dependency requires reassessment.

## Find the right check

Run from the root with Python 3.9+, the standard library and Git on a POSIX host. Tests use temporary repositories, file permissions, symbolic links and FIFOs. Keep the temporary directory outside the checkout. No package install or build step is needed.

| Changed area | Source | Focused check |
| --- | --- | --- |
| Navigation and local links | [Documentation tests](scripts/test_docs.py) | `python3 -B scripts/test_docs.py` |
| CLI examples and result contracts | [Entry point](scripts/pilot.py) · [Playbook](software-engineering/playbook/pilot.md) | `python3 -B scripts/test_examples.py` |
| Report reconciliation and replay | [Evidence](scripts/evidence.py) · [Handoff](scripts/handoff.py) | `python3 -B scripts/test_pilot.py` and `python3 -B scripts/test_handoff.py` |
| Current proof and verifier distribution | [Structured attempts](scripts/current.py) · [Shared copy](scripts/verifier_copy.py) | `python3 -B scripts/test_current.py` and `python3 -B scripts/test_verifier_copy.py` |
| Essential procedures and examples | [Practice guide](software-engineering/playbook/essential.md) | `python3 -B scripts/test_essential.py` and a manual walkthrough in isolation |
| CSV observations and delegated cases | [Synthetic brief](software-engineering/examples/essential/brief.md) · [Assignments](software-engineering/examples/essential/delegation.md) | `python3 -B scripts/test_csv_exercise.py` |
| CSV correction, combined review and handoff | [Workflow](software-engineering/workflows/essential.md) · [Expected observations](software-engineering/examples/essential/handoff.md) | `python3 -B scripts/test_csv_rehearsal.py -v` |
| Project entry and prerequisites | [Orchard cases](software-engineering/playbook/start.md) | `python3 -B scripts/test_project_entry.py -v` and `python3 -B scripts/test_essential.py` |
| Bounded diagnosis and regression | [Reported and reproduced failures](software-engineering/playbook/diagnose.md#operator-check) | `python3 -B scripts/test_debugging.py -v` and the linked CI controls |
| Versioned learning and comprehension | [Reading guide](software-engineering/playbook/learn.md#operator-check) | `python3 -B scripts/test_walkthrough.py -v` and the isolated walkthrough |
| Optional analysis replay and Impact | [Offline CLI](scripts/analysis.py) · [Startup example](software-engineering/playbook/impact.md#operator-check) | `python3 -B scripts/test_optional.py` and `python3 -B scripts/test_impact.py` |
| Independent support for an existing finding | [Interrogate cases](software-engineering/playbook/interrogate.md#operator-check) | `python3 -B scripts/test_interrogate.py -v` |
| Blind comparison of supplied alternatives | [Arena comparisons](software-engineering/playbook/arena.md#operator-check) | `python3 -B scripts/test_arena.py -v` |
| Two-arm practice evaluation and incident coverage | [Eval comparison](software-engineering/playbook/eval.md#operator-check) | `python3 -B scripts/test_practice.py -v` and `python3 -B scripts/test_comparison.py` |
| Delivery decisions and production triggers | [Ledger rehearsal](software-engineering/playbook/delivery.md#operator-check) | `python3 -B scripts/test_delivery.py -v` and `python3 -B scripts/test_pr_followup.py` |
| Retrospectives and repeated failures | [Project outcomes and proposals](software-engineering/playbook/retrospective.md#operator-check) | `python3 -B scripts/test_retrospective.py -v` and `python3 -B scripts/test_debugging.py -v` |
| Release inventory, copy and recovery | [Disposable roots](software-engineering/playbook/distribution.md) | `python3 -B scripts/test_distribution.py -v` and `python3 -B scripts/test_essential.py` |
| Offline candidate and practice evidence | [Case index](software-engineering/evals/m15/cases.md) · [local capture instructions](software-engineering/examples/journeys/README.md) | `python3 -B scripts/test_offline.py -v` plus manual comparison of decisions with each isolated role |
| Issue, CI or PR analysis | [Events](scripts/github_events.py) · [Findings](scripts/findings.py) · [PR checks](scripts/pr_followup.py) | `python3 -B scripts/test_analysis.py` and `python3 -B scripts/test_pr_followup.py` |
| Maintenance and workflow comparison | [Reviews](scripts/reviews.py) · [Scoring](scripts/comparison.py) | `python3 -B scripts/test_reviews.py` and `python3 -B scripts/test_comparison.py` |
| Recovery or evaluation controls | [M1-A](docs/m1-a.md) · [M7–M9 guides](software-engineering/README.md) | `python3 -B scripts/check_m1a.py` and the relevant `scripts/test_*.py` |

**Full regression check** — `python3 -B scripts/check.py` runs the [same sequence](scripts/check.py) locally and in [GitHub Actions](.github/workflows/checks.yml). It stops at the first failing command. Discovery includes both M1-A suites. The separate fixture controls, demo importer, maintenance measurements, freeze check and synthetic readiness example also run. Fix in-scope failures, rerun the focused test and repeat the full check. Keep the initial failure and explain any skip or gap.

**Expected negative results** — `python3 -B scripts/readiness.py check --brief` and `python3 -B scripts/qualify.py check --brief` with no records each return `NOT_VERIFIED` and exit 1. Tests check these outcomes. The synthetic M8 example returns `EXAMPLE_ONLY`. Neither permits collection.

## Verify and review

- For a behavior change, demonstrate the intended failure first, then the fix and a regression control. Exercise the public interface, missing or contradictory evidence and a denied action. Confirm the fixture and unrelated files remain intact. Check the claimed target and artifact separately.
- For guidance, follow the path from the entry point as a fresh reader. Try changed examples and inspect the expected outcome and forbidden effects. The local link checks cover simple inline Markdown links, heading fragments and the Chinese page's navigation. Add new public guides to `PAGES` in the documentation tests. Check external references and rendering separately when relevant.
- Inspect the diff and affected callers. Apply the [review rules by risk and scope](docs/architecture.md#review-across-scopes). Give a fresh reviewer the exact base, candidate, criteria and evidence for read-only inspection. Record findings and dispositions. Recheck affected behavior and renew required review after changes.
- For improvement claims, retain matched baselines, controls, exclusions, retries, costs and failure analysis. Separate synthetic measurements, actual target observations and hypotheses. Missing evidence stays open.

### Maintain the standalone verifier

Edit the [shared working rules](software-engineering/references/working-rules.md) once. The [mapping](scripts/verifier_copy.py) pairs that source with the [verifier's local reference](software-engineering/skills/xavier-feature-verification/references/working-rules.md) and each declared role's own copy. Essential remains a six-role subset. The entry remains role-specific. The pinned planning package and its workflow have their own checks and are outside this map. The verifier remains the default. Select one other declared role with `--role` for any mode.

```sh
python3 -B scripts/verifier_copy.py --preview
python3 -B scripts/verifier_copy.py
python3 -B scripts/verifier_copy.py --role xavier-pilot --preview
python3 -B scripts/test_verifier_copy.py
```

The default check reports a missing copy with exit 1. Preview shows the mapping without writing. Conflicts, links or unexpected files stop synchronization. Preserve any different copy and compare it with the last reviewed version and source. Reconcile edits under the current grant, keeping the prior file safely outside the package. With an authorized missing destination, run `python3 -B scripts/verifier_copy.py --sync-missing` to create only that file and its local reference directory if needed. Repeat to confirm `unchanged`. Recheck the diff and isolated copy. This helper has no installation destination.

## Prepare local review archives

Use a dedicated, trusted checkout with the reviewed revision available locally. The helper refuses to fetch missing objects. Inspect the entire committed file list for sensitive material, third-party notices and files outside the approved scope. The offline ZIP includes every tracked file. The [local helper](scripts/prepare_release.py) ignores untracked files and rejects tracked changes, links and known private paths. Its checks cannot detect arbitrary sensitive content. Test the [archive controls](scripts/test_prepare_release.py), run the full checks and use a new private location outside the checkout and host discovery paths.

```sh
python3 -B scripts/test_prepare_release.py
LAB=$(mktemp -d)
python3 -B scripts/prepare_release.py "$LAB/preview"
```

Keep the generated files outside Git. Compare the manifest revision with `git rev-parse HEAD`, then [check the archives](docs/releases/0.1.0.md#check-a-local-copy) and run the quick start and repository checks from a fresh unpacked source copy. Treat interrupted output as incomplete. Use a fresh location for a new attempt. This procedure creates no tags, releases or installations.

## Deliver the reviewed change

Within the current grant, own the branch, scoped commits, push, PR, CI follow-up and merge. Apply each step only to its authorized destination. A local-only request stops at the local result.

1. Stage only relevant paths. Check `git diff --cached --check` and inspect the staged patch. Commit verified work without including unrelated staged files. Review the full change from the actual PR base, including earlier commits.
2. Before **both push and merge**, check current permissions, repository policy, workflows, deployment triggers and recovery options. Production effects, including automatic deployments, require project and target authorization. Destructive operations, force pushes, shared history rewrites, discarding work, public releases and irreversible data changes need explicit approval.
3. Push to the established remote and open or update the PR. Inspect the exact failing run, job and step. Resolve in-scope failures and repeat the affected checks. Recheck the current head, base and integration candidate, required CI and reviews, open findings and any required owner decisions before merging. Never bypass protections.
4. Verify the destination and post-merge checks. For authorized deployments, verify the artifact, health and rollback path. Reconcile [uncertain effects](docs/architecture.md#delivery-with-uncertain-effects) read-only before retrying.

For a handoff, record the scope, base and candidate, checks by environment, failures, review disposition, delivery state and next eligible action. Update [current scope](docs/roadmap.md) when it changes. Keep task IDs and acceptance criteria in the plan and detailed evidence in the relevant PR or [verification history](docs/verification-history.md). Never copy secrets, private tallies or raw participant evidence into public records.
