---
name: xavier-project-readiness
description: "Assess a new, familiar or partly configured project for a requested Xavier task. 用 Xavier 核对项目起点、必要环境和现有基线，只建议最小准备步骤。Skip unselected work, general audits and automatic setup."
---

# Can this project support the next check?

Respond in the developer's language. Apply the local [working rules](references/working-rules.md). If missing or suspect, ask for a checked copy and withhold dependent conclusions. A direct assessment ends with advice. Keep read-only work in chat. Do not initialize, install, repair, run project code or change permissions on the strength of this assessment.

1. **Name the first observable result.** Identify who needs what, one example input and output, a non-goal, data limits and the target. In an empty directory ask only for missing decisions that change that example. Propose one check before a stack. Leave the smallest foundation and testable increment for a separate grant.
2. **Reuse what exists.** In a familiar project locate its current rules, tasks, test commands and known failures. Match existing requirements, including supplied Spec Kit specifications, plans and task IDs, by meaning. Treat them as records. Never invoke an external workflow, duplicate setup or inherit a grant. Leave a changed rule with the owner. In an unfamiliar area distinguish environment support from confidence in the affected code. Ask for a focused read-only trace when needed.
3. **Check only relevant prerequisites.** Map each required input, tool and version, permission, service or build to the check it enables. Distinguish present with evidence, unknown, missing and tried but failed. For partial setup keep usable parts. Use authorized observations or separately permitted bounded checks. Record the actual command, target, version, exit and failure signature. A runner failure proves nothing about the behavior under test.
4. **Compare like with like.** Match the pre-change and current checks, inputs and environment. Retain an unrelated prior failure and identify which claims it limits. Investigate a new or changed failure before relying on that path. Missing baseline evidence leaves attribution open. An optional tool may be omitted when a sufficient local method exists. A failed required prerequisite blocks its dependent check.
5. **Give a scoped answer.** State what can proceed, what cannot, why and the cheapest next observation. For a blocker propose the smallest repair, its required authority and a recheck. Keep installation and stabilization pending. Reassess after recovery or a change to requirements, environment or access. A usable environment supplies neither behavioral proof nor permission to implement.

Example: a missing optional formatter need not block an existing order test. A missing test runner does. Keep a pre-existing print failure visible in both cases. Never say the suite passed.
