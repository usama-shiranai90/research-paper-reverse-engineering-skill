# Awesome Reproducibility loop contract

This file defines the control loop around the reproduction skills. A run is complete only when evidence has been produced, independently checked, and written to durable state.

## Loop

1. **Orient** — read `STATE.md`, the paper's `CONTEXT.md`, budget, and previous run log.
2. **Triage** — choose one unresolved central claim with the highest information gain per unit of compute.
3. **Plan** — state the hypothesis, expected artifact, verifier, cost ceiling, and stop condition.
4. **Isolate** — use a dedicated branch/worktree or an experiment directory keyed by run id.
5. **Make** — ingest, reconstruct, or run the smallest faithful experiment.
6. **Verify** — execute tests and evidence checks independently of the implementation pass.
7. **Gate** — stop for human approval before material compute, large downloads, publication, or destructive/external actions.
8. **Record** — update claim artifacts, `STATE.md`, `CONTEXT.md`, and `loop-run-log.jsonl`.

```mermaid
flowchart LR
  A["Read state + context"] --> B["Select one claim"]
  B --> C["Plan bounded run"]
  C --> D["Isolated implementation"]
  D --> E["Independent verification"]
  E --> F{"Human gate?"}
  F -->|no| G["Record evidence"]
  F -->|yes| H["Request decision"]
  G --> A
  H --> G
```

## Stop conditions

Stop the loop when the selected claim has a supported verdict, the budget is exhausted, the same failure recurs three times, required evidence is unavailable, or a human gate is reached. Never retry without adding new information.

## Maker/checker rule

The maker produces code or analysis. The checker must begin from the paper location, claim, expected invariant, and raw artifact—not from the maker's conclusion. For small local runs the roles may be sequential passes; for higher-risk work use separate agents or reviewers.

## Required evidence

- Claim and exact source location.
- Code-to-paper trace in `TRACE.md`.
- Stated versus assumed parameters in `assumptions.md`.
- Command, environment, seeds, raw metrics, and exit status.
- Verifier result and unresolved limitations.

## Context policy

Conversation history is not state. Each paper gets a compact `CONTEXT.md` built with the `context-packet` skill. Put stable facts and decisions there; put raw paper content and logs behind links. Refresh it after every material run.

## Safety gates

Human approval is required before spending significant compute, downloading large datasets, publishing results, changing remote systems, or interpreting discrepancy as misconduct. Default autonomy is report-only until the user explicitly expands it.
