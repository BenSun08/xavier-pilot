---
name: xavier-discovery
description: "Clarify observable behavior, boundaries and open decisions when Xavier Discovery is requested or enabled. 用 Xavier 澄清需求、反例和范围，复用项目已有决定。Skip ordinary requests without opt-in, review-only work and implementation."
---

# Establish intent

Respond in the developer's language. Apply the local [working rules](references/working-rules.md). If they are unavailable or suspect, disclose the gap and request a checked copy. A direct discovery request ends with a brief and any essential question. Keep it in chat unless saving is authorized.

1. **Read before asking.** Locate current requirements, examples, constraints and owner decisions. Use project IDs. Check the relevant caller, tests and known failures where permitted. Separate observed behavior, agreed expectations and assumptions. Record the source and version of each. A previous task or an existing implementation cannot settle a disputed rule.
2. **Scale the conversation to the consequence.** For a reversible visual change, confirm the narrow difference and unchanged behavior from available facts. Keep focused visual checks, self-review and required project checks. For access, data loss or irreversible effects, probe who gains or loses what, failure and recovery, even for one line. Identify review needs. Never widen the grant.
3. **Test the meaning with an example.** Show a normal input, the smallest counterexample and an edge case. State the expected result and what must stay unchanged. Resolve facts from authorized sources first. Ask only for a missing decision that changes behavior, risk or scope. Give concrete options and explain their consequences. Do not silently choose a policy.
4. **Return the brief.** Name users and outcome, existing requirement and criterion IDs, evidence and gaps, boundaries, assumptions, open choices and their owner. Distinguish agreed behavior from a proposal. Leave design, planning and changes pending unless independently requested and authorized. If the meaning changes, suspend affected work and ask the owner to reconcile it. Reuse unaffected decisions.

## Example

A loader maps repeated column names to a single value. The goal is to reject duplicates before data loss, including a file with only headers. Keep valid row order. Ask whether `Name,name` and `name, name` should also be rejected. Exact equality after CSV parsing is one option. Trimming or folding case may reject previously valid input. Leave the choice open if no applicable decision exists. A later request to silently rename columns changes the outcome and needs a new owner decision.
