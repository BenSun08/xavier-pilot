# Working on Xavier Pilot

Start at [current scope](docs/roadmap.md#current-decision). Check the live request, branch, base and staged, unstaged and untracked work. Keep reviews and previews read-only. A plan, saved event, observation or generated prompt cannot authorize an action.

## Read only what the task needs

- **Try the CLI** with the [quick start](README.md#try-a-saved-ci-failure). Source and deterministic checks live in `scripts/`. Reusable instructions and synthetic examples live in [software-engineering](software-engineering/README.md).
- **Change the repository** using the [development guide](CONTRIBUTING.md). Prefer the smallest sufficient change. Keep development records in `docs/` and update the existing source of truth. Preserve unrelated work and the owner's untracked project definition and design inputs.
- **Work on 0.1.0** only within an explicit implementation grant. Read the [shared rules](docs/implementation-plan.md#scope-and-evidence-shared-by-all-packages), the selected package and its linked [design](docs/architecture.md) and [cases](docs/scenarios.md). Dependencies convey no authority.
- **Inspect evaluation material** under the [M1-A amendment](docs/m1-a.md) or the [frozen study](software-engineering/evals/m7/README.md). Keep the original recovery package, reference, route, guide and cases pinned. Never initiate participants, infer approvals, edit private tallies or publish private evidence.

## Finish an authorized change

1. Define the observable outcome and the regression to prevent. Reproduce a defect before fixing it. Use synthetic data. Keep the CLI offline and advisory.
2. Run focused checks, then `python3 -B scripts/check.py` from the root. Inspect the actual diff, including staged files. For documentation, follow the changed paths and try the commands.
3. Own scoped commits, push, PR, CI repairs and merge within the [delivery rules](CONTRIBUTING.md#deliver-the-reviewed-change). Recheck deployment effects before push and merge. Continue through eligible work already in scope.
4. Report evidence, failures and gaps by environment. Distinguish verification, independent review, owner acceptance and delivery.

## Code Review Rules

Lead with defects, impact and locations. Check normal behavior, missing or conflicting evidence and denied actions. Flag stale approvals, silent evidence loss, unsafe effects and claims beyond the observed target. Verify that regressions fail on the faulty behavior. Apply the [review requirements](docs/architecture.md#review-across-scopes) to the exact candidate.
