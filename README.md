# Awesome Reproducibility

### Paper2Code for reproducible research.

Awesome Reproducibility is an agent-driven **paper2code** toolkit: it turns research
papers into runnable, traceable Python so their published claims can be reproduced—even
when the original code is missing. It converts a paper into atomic claims, reconstructs
the method, runs budget-aware experiments, and records exactly what reproduced, what
did not, and why.

[![CI](https://github.com/usama-shiranai90/awesome-reproducibility/actions/workflows/validate.yml/badge.svg)](https://github.com/usama-shiranai90/awesome-reproducibility/actions/workflows/validate.yml)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Codex Plugin](https://img.shields.io/badge/Codex-plugin-111827)](.codex-plugin/plugin.json)
[![Claude Code](https://img.shields.io/badge/Claude_Code-plugin-D97757)](.claude-plugin/plugin.json)

> Reproduce evidence, not impressions. Every claim, assumption, code unit, and result
> remains traceable to the paper.

## From paper to code—and code to evidence

Published results are often difficult to validate: code may be unavailable,
hyperparameters may be incomplete, and a headline metric may hide several independent
claims. Awesome Reproducibility creates an auditable paper2code path from source
material to executable evidence.

- **Claim-level verification** — evaluate each result independently instead of giving
  an entire paper a simplistic pass/fail verdict.
- **Paper-to-Python reconstruction** — rebuild architectures, equations,
  hyperparameters, and algorithms in PyTorch by default.
- **Source traceability** — map generated modules and configuration values back to
  sections, equations, tables, and figures.
- **Explicit uncertainty** — record every missing detail in an assumptions ledger and
  identify high-leverage choices.
- **Bounded agent loops** — use budgets, stop conditions, maker/checker verification,
  durable state, and human approval gates.
- **Portable skills** — use the same focused workflow with Codex or Claude Code.

## What it produces

```text
<paper-id>/
├── CONTEXT.md          # bounded handoff context and next action
├── paper/              # normalized Markdown, figures, tables, equations
├── claims.jsonl        # atomic, source-linked claim ledger
├── assumptions.md      # unspecified details and chosen interpretations
├── experiments/        # runnable code, configs, logs, and metrics per claim
├── environment.lock    # dependencies, hardware, and random seeds
└── findings.md         # evidence, verdict, confidence, and limitations
```

A reconstructed method follows a predictable contract:

```text
experiments/<method>/
├── config.yaml         # stated and assumed hyperparameters
├── model.py            # architecture mirroring paper terminology
├── losses.py           # objectives and operators by equation
├── data.py             # datasets, splits, and preprocessing
├── train.py            # training or inference algorithm
├── eval.py             # exact metrics required by the claims
├── TRACE.md            # paper-to-code provenance map
└── README.md           # setup, commands, assumptions, and limits
```

## Workflow

```mermaid
flowchart LR
  A["Ingest paper"] --> B["Extract claims"]
  B --> C["Build context"]
  C --> D["Reconstruct method"]
  D --> E["Plan bounded experiments"]
  E --> F["Run + verify"]
  F --> G["Analyze discrepancies"]
  G --> H["Publish evidence trail"]
```

| Phase | Skill | Primary artifact |
|---|---|---|
| Ingest | `paper-ingest` | `paper/structure.json` |
| Extract | `claim-extraction` | `claims.jsonl` |
| Context | `context-packet` | `CONTEXT.md` |
| Reconstruct | `method-reconstruction` | Traceable Python project |
| Plan | `reproduction-planning` | `experiments/plan.md` |
| Analyze | `discrepancy-analysis` | `findings.md` |
| Publish | `trackio-logbook` | Evidence logbook |

## Quick start

```bash
git clone https://github.com/usama-shiranai90/awesome-reproducibility.git
cd awesome-reproducibility
python scripts/validate_plugin.py
```

Then give your coding agent a paper and a compute budget:

```text
Reproduce the central claims in arXiv:2401.01234. The authors released no code.
Use PyTorch, keep the run under 20 GPU-hours, and ask before downloading large data.
```

Or start from a local Markdown paper with companion assets:

```text
Reproduce the central claims in papers/example/paper.md. Figures and tables are in
the same directory. Build the smallest faithful smoke test before full experiments.
```

The orchestrator ingests the source, builds a claim ledger, reconstructs missing code,
and proposes an experiment plan before spending material compute.

### Agent installation

- **Codex:** install this repository as a local plugin, or copy `skills/` into the
  configured skills directory.
- **Claude Code:** use `.claude-plugin/plugin.json` through the local-plugin workflow.

Both integrations share the same skills, evidence schema, and loop contract.

## Loop and context engineering

Awesome Reproducibility treats agent work as an observable control loop rather than one long
prompt. Every iteration reads durable state, selects one unresolved claim, defines an
artifact and verifier, performs the cheapest informative action, and records the
outcome.

- [`LOOP.md`](LOOP.md) defines the lifecycle, gates, and stop conditions.
- [`STATE.md`](STATE.md) provides durable repository memory.
- [`loop-budget.md`](loop-budget.md) caps retries, runtime, compute, and concurrency.
- [`loop-run-log.jsonl`](loop-run-log.jsonl) stores append-only execution history.
- `CONTEXT.md` keeps paper-specific handoffs compact and source-linked.

Human approval is required before significant compute, large downloads, public
publication, destructive actions, or claims about research misconduct.

## Repository structure

```text
awesome-reproducibility/
├── .codex-plugin/      # Codex plugin manifest
├── .claude-plugin/     # Claude Code compatibility manifest
├── agents/             # end-to-end reproduction orchestrator
├── skills/             # seven focused, independently validated skills
├── examples/           # toy paper and complete reconstruction
├── scripts/            # repository validation
└── .github/            # CI and contribution templates
```

## Principles

1. **The evidence trail is the product.** Log assumptions, dead ends, environment
   details, and limitations—not only successful metrics.
2. **Discrepancy is not misconduct.** Missing details, seeds, library versions,
   dataset revisions, and implementation bugs are ordinary explanations that must be
   investigated first.
3. **Small faithful runs come first.** A deterministic smoke test is more valuable
   than an ambitious experiment that cannot be audited or completed.
4. **Humans retain judgment.** Agents gather and check evidence; people approve
   budgets, publication, and consequential interpretations.

## Project status

Awesome Reproducibility is an early-stage open-source project. The plugin structure, core skills,
loop controls, CI validation, and a toy reconstruction are available. Real-world
paper evaluations and additional domain packs are the next priority.

## Contributing

Contributions are welcome, especially:

- ingest backends for better figure, table, and LaTeX extraction;
- domain packs for vision, NLP, reinforcement learning, systems, and theory;
- consistency checks and reproducibility evaluation sets;
- documented reproduction case studies.

Read [`CONTRIBUTING.md`](CONTRIBUTING.md) before opening a pull request. Please keep
the central commitment intact: produce careful, checkable evidence without making
unsupported accusations.

## Acknowledgements

The control-loop design adapts concepts from
[Cobus Greyling's Loop Engineering](https://cobusgreyling.github.io/loop-engineering/):
skills, durable state, isolated work, maker/checker verification, budgets,
observability, connectors, and human gates.

## License

Licensed under the [Apache License 2.0](LICENSE).
