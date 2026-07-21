---
name: context-packet
description: Build, refresh, or compact a durable context packet for a paper-reproduction run. Use when starting or resuming a paper, before handing work to another agent, when conversation context is growing, or after a run changes claims, assumptions, evidence, blockers, or next actions.
---

# Context Packet

Create `<paper-id>/CONTEXT.md` as the bounded entry point for every run. Treat it as an index of decisions and evidence, not a transcript or paper summary.

## Build the packet

1. Read `STATE.md`, the claim ledger, assumptions, experiment plan, findings, and the most recent relevant run records.
2. Keep only facts needed to choose or verify the next action.
3. Separate source-grounded facts, decisions, assumptions, and unresolved questions.
4. Link to raw artifacts instead of copying them.
5. Record freshness and provenance for every mutable fact.
6. Fit the packet within the budget in `references/context-schema.md`; compact before exceeding it.

## Update discipline

- Preserve stable identifiers for claims, assumptions, runs, and artifacts.
- Replace superseded summaries but retain the decision trail in the linked source file.
- Never promote an inference to a paper fact.
- Mark conflicting evidence explicitly.
- End with exactly one recommended next action and its stop condition.

## Handoff

Another agent should be able to read `CONTEXT.md`, open only its linked artifacts, and perform the next action without relying on conversation history. If it cannot, repair the packet before continuing.
