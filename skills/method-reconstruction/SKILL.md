---
name: method-reconstruction
description: >
  Reverse-engineer a computer-science / machine-learning / mathematics paper into a
  runnable, traceable Python codebase when the authors released no code — the core of
  the toolkit. Use when the user says "the authors gave no code", "turn this paper
  into Python", "reconstruct this architecture/algorithm/loss from the paper",
  "reverse engineer this ML method so we can validate it", or when a claim needs code
  before it can be tested. Extracts the model ARCHITECTURE, the MATHEMATICS (losses,
  update rules, equations), the HYPERPARAMETERS, and the ALGORITHM/procedure, and
  emits a structured Python project where every code unit cites its source in the
  paper. Logs every unspecified detail into an assumptions ledger. Run after
  claim-extraction and before reproduction-planning.
---

# Method Reconstruction (paper → Python)

Rebuild the paper's method as a **runnable Python codebase** that another researcher
can read, execute, and check against the paper. The goal is validation: turning a
prose-and-equations description into code makes it possible to test whether a
published result is actually reproducible and technically sound. Two things make a
reconstruction trustworthy rather than lucky — **traceability** (every line of code
points back to where in the paper it came from) and an explicit **assumptions ledger**
(every detail the paper omitted, and the value you chose).

## Domain and defaults

Scope is CS / ML / mathematics. Assume the paper describes some combination of a
model architecture, an objective/optimization, a training or inference procedure, and
theoretical results. Default stack: **Python 3 + PyTorch**, NumPy for numerics. Use
JAX or TensorFlow instead only if the paper's method is expressed in a way that
strongly implies it (e.g. explicit `vmap`/`grad` functional style) or the user asks.
State the framework choice in the reconstruction README.

## The four extraction targets

Work from the strongest evidence down (released pseudocode > equations > prose >
"standard settings"/citations). For *how* to pull each target out of an ML paper —
including reading an architecture figure with vision — see
`references/extraction-patterns.md`.

1. **Architecture** — the model: modules, layer types, dimensions, connectivity,
   normalization, activations. Sources: architecture figures, method prose, dimension
   tables. Reconstruct as `model.py` mirroring the paper's module names.
2. **Mathematics** — objectives, loss terms, novel operators, update rules, and (for
   theory papers) the key definitions/lemmas the result depends on. Translate each
   equation literally into a function, keeping the paper's notation and citing the
   equation id (`# eq 7`). Reconstruct as `losses.py` / `ops.py`.
3. **Hyperparameters** — optimizer, LR and schedule, batch size, epochs, weight
   decay, init, augmentation, seeds. Usually in an appendix or a table. Every one
   becomes a value in `config.yaml`, marked `stated` or `assumed`.
4. **Algorithm / approach** — the procedure tying it together: the training loop,
   sampling, the specific trick the paper is *about*. Reconstruct as `train.py`,
   mirroring any `Algorithm N` pseudocode step for step.

## The output: a traceable Python project

Emit a project per reconstructed method (the exact file contract, config schema, and
`TRACE.md` format are in `references/python-reconstruction.md`):

```
experiments/<method>/
├── config.yaml     # every hyperparameter: value + source + stated|assumed
├── model.py        # architecture; module names mirror the paper
├── losses.py       # objectives/operators, one fn per equation (# eq N)
├── data.py         # dataset, splits, preprocessing, augmentation
├── train.py        # the algorithm / training loop (mirrors Algorithm N)
├── eval.py         # metric computation matching the tested claim exactly
├── requirements.txt
├── README.md       # what was specified, what was assumed, how to run
└── TRACE.md        # paper ↔ code map: every unit → section/eq/table/figure
```

## The assumptions ledger (`assumptions.md`)

Every time the paper doesn't tell you something the code needs, log it. This is what
lets a reader see exactly where your run could diverge from theirs.

```
| id  | claim(s) | what's unspecified        | value chosen        | basis                          |
|-----|----------|---------------------------|---------------------|--------------------------------|
| A-1 | C-01,C-03| optimizer                 | SGD, momentum 0.9   | field default for ResNet       |
| A-2 | C-01     | LR schedule               | cosine, 200 epochs  | matches "trained to convergence"|
| A-3 | C-03     | data augmentation         | RandomCrop+HFlip    | standard CIFAR; paper silent   |
| A-4 | all      | weight init               | Kaiming normal      | PyTorch default                |
```

Rate each assumption's **leverage** — how much the final number could swing if you
guessed wrong. High-leverage assumptions (LR, augmentation, batch size, init) become
`config.yaml` values so a sensitivity check is a one-line change, and they get a note
in the eventual logbook.

## Discipline

- **Traceability is mandatory.** Every module, loss, and hyperparameter cites a paper
  location, in code comments and in `TRACE.md`. A reconstruction a reviewer can't map
  back to the paper can't validate the paper.
- **Mirror the paper's notation and module structure** so code diffs cleanly against
  the equations and figures.
- **Determinism first**: fix seeds, set deterministic flags, pin versions in
  `requirements.txt`. Aim for a run another agent can reproduce before you worry about
  matching the paper's number.
- **Build the smallest faithful version first** — a 1-epoch / tiny-subset smoke test
  that exercises the whole pipeline beats a perfect implementation that never runs.
- **Do not silently "improve" the method.** Keep the paper's version as primary; note
  any variant of your own separately. Reconstruction tests *their* claim, not your
  redesign.

## When reconstruction is genuinely underdetermined

Some ML papers cannot be reduced to a single implementation — too much is missing.
When that happens:

- Say so, and mark the affected claims `INCONCLUSIVE (under-specified)`.
- If a few discrete readings are plausible, implement the 2–3 most likely and report
  the range of outcomes. "The claim only holds under one of four equally-plausible
  interpretations of eq 5" is itself an important validation finding.
- For a pure-theory result with no experiment, reconstruct what you can as executable
  checks (a numerical verification of a bound, a small simulation of a lemma's claim)
  and be explicit that this supports but does not prove the theorem.

## Output

The Python project under `experiments/<method>/`, the populated `assumptions.md`, and
a short reconstruction note per central claim: what the paper specified, what you
assumed, which assumptions are high-leverage, and the exact command to run it.
