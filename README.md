**English** · [简体中文](README.zh-CN.md)　[Try it](#try-a-saved-ci-failure) · [Skills](#choose-your-crew) · [Cases](#three-calls-you-get-to-make) · [0.1.0](docs/releases/0.1.0.md)

![Xavier Pilot — a light aircraft following a dotted route over the mountains at sunset](docs/assets/brand/xavier-pilot.webp)

# You set the destination. Stay in command.

**Xavier Pilot** helps you set boundaries for an AI coding assistant. Ask for a diagnosis, a plan or a specific change. See what the tests proved and what still needs a human decision. The project includes 16 skills and a standalone offline Python CLI.

`0.1.0 · offline preview`　`Python 3.9+`　[Apache 2.0](LICENSE)　[What's still unverified](docs/roadmap.md#current-decision)

## Try a saved CI failure

**The Mac tests passed. The Windows launch failed. Which log line would you chase first?**

![Animated excerpts from the synthetic run. The Windows launcher cannot import import_view. Analysis passes, the build fails and the cause is still open.](docs/assets/demos/ci.gif)

Run the same synthetic case from the repository root in a POSIX shell with Python 3.9+. The command uses the standard library and local files. You can try it without a model, credentials, extra packages or network access.

```sh
D=software-engineering/examples
python3 -B scripts/pilot.py event workflow_run \
  "$D/run.json" --jobs "$D/jobs.json" \
  --target "$D/target.json" --brief
```

Look for **analysis PASS · build FAIL**. The analysis finished successfully. The Windows build still failed.

<details>
<summary><b>Follow the clues</b> · Why the missing screenshot can wait</summary>

1. In [run 71, attempt 2](software-engineering/examples/jobs.json), Windows job 14 fails at step 4. Log line 3 reports `ModuleNotFoundError` for `import_view` at `importer.py:10`.
2. The screenshot error comes later. The app may never have reached the screen. The green macOS job checked row order.
3. Compare the package contents with the runtime search path. A missing file and a file Python cannot find would produce the same symptom. [Work through both explanations](software-engineering/playbook/diagnose.md).

Drop `--brief` for JSON. [Save and reopen a handoff](software-engineering/playbook/pilot.md#save-and-resume) to check whether the evidence still applies to a new target.

</details>

## Where should the assistant stop?

Try this request with the [CSV exercise](software-engineering/examples/essential/review-brief.md).

> Review the duplicate-header check. What happens if the entire file is just `id,id`? Give me the finding and stop before changing any files.

The proposed check sits inside the row loop. With zero rows it never runs. A review can end right there. If you later ask for a fix, there's another question worth asking. **When the new import fails, what happens to the old data?**

<details>
<summary>Trace the change from the first question to the handoff</summary>

```mermaid
flowchart TD
    A["What did you ask for?"] --> B["Review only"]
    B --> C["Report the missed header and stop"]
    A --> D["Plan only"]
    D --> E["Separate loader and UI work, then stop"]
    A --> F["Approved change"]
    F --> G["Test the loader and check the caller"]
    G --> H{"Previous rows still visible?"}
    H -->|No| I["Hold the change and report the loss"]
    H -->|Yes| J["Record the target and remaining checks"]
```

In the [six-skill walkthrough](software-engineering/workflows/essential.md), the loader passes its tests but the simulated caller clears the old rows. The [worked handoff](software-engineering/examples/essential/handoff.md) keeps the feature on hold. A saved record never grants permission to edit, push or release.

</details>

## Choose your crew

Start with [Pilot](software-engineering/skills/xavier-pilot/SKILL.md) for help choosing a skill, or go straight to a specialist such as [Feature Verification](software-engineering/skills/xavier-feature-verification/SKILL.md). Each skill is a set of instructions. The CLI reads saved evidence separately.

![Four cumulative presets. Essential has six skills, Learning eight, Advanced twelve and Complete sixteen.](docs/assets/diagrams/presets.svg)

| Preset | What you want to do |
| --- | --- |
| **Essential · 6** | [Define, plan, implement, verify and review one change](software-engineering/playbook/essential.md) with Pilot. |
| **Learning · 8** | [Find a starting point](software-engineering/playbook/start.md) and [predict what the code does](software-engineering/examples/orchard/exercise.md) before reading the [walkthrough](software-engineering/playbook/learn.md). |
| **Advanced · 12** | [Trace an impact](software-engineering/playbook/impact.md), [recheck a finding](software-engineering/playbook/interrogate.md), [compare options](software-engineering/playbook/arena.md) or [evaluate a practice](software-engineering/playbook/eval.md). |
| **Complete · 16** | Add [project readiness](software-engineering/playbook/start.md), [debugging](software-engineering/playbook/diagnose.md), [delivery checks](software-engineering/playbook/delivery.md) and a [retrospective](software-engineering/playbook/retrospective.md). |

Presets select files. You choose each optional analysis and what actions to allow. [Explore all 16 skills](software-engineering/playbook/offline.md) or [rehearse a copy and recovery in temporary folders](software-engineering/playbook/distribution.md). Actual host discovery is still unverified.

## Three calls you get to make

These are synthetic exercises. Pick one, make a prediction, then open the result.

<details>
<summary><b>AI &amp; data</b> · The score rose from 4/6 to 5/6. Would you switch?</summary>

![Six hand-labeled messages. The candidate fixes A3 and A6 but misses the previously correct refund request A5.](docs/assets/screenshots/routing.png)

**Hold.** The new rules miss a clear refund request. The exercise forbids losing a previously correct clear case. The retry stays separate. [Compare the invented predictions](software-engineering/examples/journeys/README.md#ai-and-data).

</details>

<details>
<summary><b>Web</b> · If the Export button is disabled, are the records safe?</summary>

![The Ledger exercise shows a disabled viewer button and an enabled editor button with a focus outline.](software-engineering/examples/journeys/ledger-520.png)

**You still need a server-side check.** This local page only previews a record. [Compare both layouts and the permission change](software-engineering/examples/journeys/README.md#web).

</details>

<details>
<summary><b>Desktop</b> · After a bad import, are IDs 7, 2 and 5 still there?</summary>

![The offscreen Orchard sample displays Duplicate column and keeps 7, 2, 5 in order.](docs/assets/screenshots/orchard.png)

**Yes, in this separate Qt sample.** The screenshot comes from the macOS offscreen exercise. It cannot settle the Windows check in the earlier handoff. [Follow the packaged example](software-engineering/examples/journeys/README.md#desktop).

</details>

## Keep exploring

- **Investigate** a [saved issue or CI run](software-engineering/playbook/pilot.md#investigate-a-saved-issue-or-failed-workflow), a [stale PR review](software-engineering/playbook/pilot.md#follow-up-on-a-saved-pull-request) or [recurring failures](software-engineering/playbook/pilot.md#compare-verification-snapshots).
- **Verify** [one acceptance criterion](software-engineering/playbook/pilot.md#verify-one-criterion-without-losing-the-rest), [reopen an earlier decision](software-engineering/playbook/pilot.md#recover-a-decision-in-a-fresh-session) or [compare matched attempts](software-engineering/playbook/pilot.md#compare-saved-workflow-attempts).
- **Read the design** in the [architecture](docs/architecture.md), [scenarios](docs/scenarios.md), [glossary](GLOSSARY.md) and [implementation plan](docs/implementation-plan.md). The [original planning-only route](software-engineering/playbook/resume.md) stays separate.
- **Check the limits** in the [offline cases](software-engineering/evals/m15/cases.md), [evaluation index](software-engineering/README.md) and [roadmap](docs/roadmap.md). Live testing is paused. Real-world benefits and release readiness remain open.

## Check the project

From the repository root on a POSIX host with Git and Python 3.9+, run the [CI checks](.github/workflows/checks.yml).

```sh
python3 -B scripts/check.py
```

[Contribute](CONTRIBUTING.md) · [Instructions for coding agents](AGENTS.md) · [Changelog](CHANGELOG.md) · [Credits](software-engineering/playbook/offline.md#compatibility-and-attribution)
