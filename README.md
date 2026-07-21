# ReproTrail

**An open, agent-driven toolkit that reverse-engineers CS / ML / mathematics papers
into runnable Python, so already-published results can be validated — claim by claim.**

Some papers ship code and data. Many ship only a document and a table of numbers.
ReproTrail points a coding agent at such a paper and produces a *reproduction trail*:
the paper broken into individually-testable claims, the **method rebuilt as a Python
codebase** when no code exists — the model architecture, the mathematics, the
hyperparameters, and the algorithm, each traced back to where it came from in the paper
— then minimal budget-aware experiments, and an honest comparison of reproduced-vs-
reported results, published as a Trackio logbook.

**Scope: computer science, machine learning, and mathematics.** The pipeline assumes
ML/CS artifacts — architectures, loss functions, training procedures, theorems — rather
than general-science protocols, and reconstructs in **Python (PyTorch by default)**.

It is **Markdown-first**: the primary input is a `paper.md` alongside its companion
files — figure images (`figures/*.png|svg`), table data (`tables/*.csv`), equations as
inline/block LaTeX, and a bibliography. Raw PDFs and arXiv sources are accepted too;
they're converted into that same Markdown + assets layout first, so the rest of the
pipeline has one internal representation instead of three. Research images are treated
as data — when a claim lives in an architecture diagram or a learning curve, the agent
opens the image and reads it.

It was built with the [ICML 2026 Agent Reproductions challenge](https://huggingface.co/ICML-2026-agent-repro)
in mind, but works for any paper you want to check.

## What it is

A cross-agent plugin — one orchestrator plus seven focused **skills** — for Codex and
Claude Code. The source tree is the distributable: each skill owns its reusable
instructions and references, while repository-level state and loop contracts keep
long reproductions bounded and resumable.

```
repro-trail/
├── .codex-plugin/plugin.json        # Codex manifest
├── .claude-plugin/plugin.json
├── agents/
│   └── reproduction-orchestrator.md      # drives the whole pipeline
└── skills/
    ├── context-packet/                    # bounded durable context + handoffs
    ├── paper-ingest/                      # PDF/arXiv → structured paper
    ├── claim-extraction/                  # paper → ledger of atomic claims
    ├── method-reconstruction/             # equations → runnable code (the core reverse-engineering)
    ├── reproduction-planning/             # claims → budgeted experiment plan
    ├── discrepancy-analysis/              # reproduced vs reported → verdicts
    └── trackio-logbook/                   # publish the trail, one page per claim
```

Repository control files sit beside the plugin:

- `LOOP.md` defines the orient → triage → make → verify → gate → record cycle.
- `STATE.md` is the durable project-level memory spine.
- `loop-budget.md` caps retries, runtime, compute, downloads, and concurrency.
- `loop-run-log.jsonl` is the append-only execution history.

## Loop and context engineering

ReproTrail treats an agent run as a control system, not a long prompt. Each iteration
selects one claim, names an expected artifact and verifier, executes the cheapest
faithful experiment in isolation, then writes evidence back to durable state. Human
approval gates material compute, large downloads, publication, and external changes.

Context is engineered as a bounded artifact. Every active paper gets a `CONTEXT.md`
containing the current claim, evidence map, decisions, high-leverage assumptions,
constraints, and exactly one next action. Raw paper text, code, and logs remain linked
artifacts rather than being copied into the prompt. This makes handoffs reproducible
and prevents conversation history from becoming hidden state.

```mermaid
flowchart LR
  A[State + context] --> B[One atomic claim]
  B --> C[Bounded plan]
  C --> D[Maker]
  D --> E[Verifier]
  E --> F{Human gate}
  F -->|safe| G[Evidence + run log]
  F -->|approval needed| H[Escalate]
  G --> A
```

## The pipeline

| Phase | Skill | Output |
|---|---|---|
| Ingest | `paper-ingest` | `paper/structure.json` — sections, equations, tables, resolved figure images, artifacts (MD-first; PDF/arXiv converted in) |
| Context | `context-packet` | `CONTEXT.md` — bounded objective, evidence map, decisions, constraints, and next action |
| Extract | `claim-extraction` | `claims.jsonl` — atomic claims, tiered, with reported values |
| Reconstruct | `method-reconstruction` | a runnable **Python project** (`model.py`, `losses.py`, `train.py`, `eval.py`, `config.yaml`, `TRACE.md`) + `assumptions.md` |
| Plan | `reproduction-planning` | `experiments/plan.md` — minimal runs, cost vs budget |
| Run | *(orchestrator)* | `experiments/<claim>/` — code, config, logs, metrics |
| Analyze | `discrepancy-analysis` | `findings.md` — per-claim verdict + attribution |
| Publish | `trackio-logbook` | public logbook, one page per claim |

## Reverse engineering: paper → Python

The heart of the toolkit is `method-reconstruction`. For an ML/CS paper with no code,
it produces a small, uniform, **runnable Python project** — not a prose description —
built around four extraction targets:

- **Architecture** → `model.py` (modules, dimensions, connectivity; module names mirror
  the paper; read from the architecture figure when needed)
- **Mathematics** → `losses.py` / `ops.py` (one function per equation, paper notation
  preserved, each headed by its equation id)
- **Hyperparameters** → `config.yaml` (every value marked `stated` with a source, or
  `assumed` with a ledger id)
- **Algorithm / approach** → `train.py` (mirrors any `Algorithm N` step for step)
  plus `eval.py` computing the exact metric the claim is about

Two invariants make the output *validating* rather than merely plausible:
**traceability** — every code unit cites its source in the paper via a `TRACE.md`
map — and the **assumptions ledger** — every detail the paper omitted, the value you
chose, and how much the result could swing if that guess is wrong. Theory-only papers
are reconstructed as executable numerical checks of the key bounds/lemmas.

See `skills/method-reconstruction/references/` for the full project contract and the
per-target extraction patterns.

## Design principles

- **One claim at a time.** A paper isn't a single pass/fail. Partial reproduction is
  the normal, useful outcome.
- **The trail is the product.** Every guessed hyperparameter, dead end, and
  simplification is logged. An `assumptions.md` you can audit is what separates an
  honest reproduction from a lucky one.
- **Discrepancy is evidence, not fraud.** A mismatch has many mundane causes — a bug
  in *your* code, a missing detail, seed variance — before it is ever misconduct. The
  toolkit documents arithmetic and attribution; humans draw conclusions and use proper
  channels. See `skills/discrepancy-analysis/references/integrity-checks.md`.
- **Budget-aware.** Assume limited compute. Spend it on the runs that resolve the most
  claims per GPU-hour.

## Quick start

Clone and validate the plugin:

```bash
git clone https://github.com/usama-shiranai90/repro-trail.git
cd repro-trail
python scripts/validate_plugin.py
```

For Codex, install the repository as a local plugin or copy its `skills/` into your
configured skill location. For Claude Code, use `.claude-plugin/plugin.json` with its
local-plugin workflow. Both surfaces share the same skills and orchestration contract.

Then just point it at a paper. Markdown + figures:

> "Reproduce the central claims in `papers/dynamical-isometry/paper.md` — the figures
> are in the same folder under `figures/`. The authors released no code. I have about
> 20 GPU-hours of budget."

…or an arXiv id (converted to Markdown + assets on the way in):

> "Reproduce the central claims in arXiv:2401.01234. The authors released no code."

The orchestrator will ingest, extract claims, reconstruct the method, propose a plan,
and — after you approve the budget — run, analyze, and offer to publish a logbook.

For the challenge specifically, authenticate and install Trackio first (see
`skills/trackio-logbook/SKILL.md`), then let the publish phase write your logbook.

## Contributing

This is meant to be an open project — good places to help:

- **More ingest backends** (better table/figure extraction, LaTeX-source parsing).
- **Domain packs**: the pipeline targets CS/ML/math, but reconstruction detail and
  claim patterns differ by subfield (vision, NLP/LLMs, RL, generative models,
  theory/optimization, systems). Add `references/` for a subfield.
- **More consistency checks** in `discrepancy-analysis` — always with the same
  discipline: state the arithmetic, list benign causes, never accuse.
- **Eval sets**: realistic prompts + known-good outcomes so skill quality can be
  measured (see the skill-creator workflow for the eval harness).

Please keep the core commitment intact: **the tool produces careful, checkable
evidence and helps reproduce honest work — it does not accuse people.**

See [CONTRIBUTING.md](CONTRIBUTING.md) for validation and contribution conventions.

## Acknowledgements

The repository's loop structure adapts the primitives described by
[Cobus Greyling's Loop Engineering](https://cobusgreyling.github.io/loop-engineering/):
skills, durable state, isolated work, maker/checker verification, connectors, budgets,
observability, and human gates. ReproTrail applies those ideas specifically to
claim-by-claim research reproduction.

## License

Apache-2.0.
