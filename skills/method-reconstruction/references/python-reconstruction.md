# Python reconstruction — the output contract

The reconstruction of a method is a small, runnable Python project. Keep it uniform
so reviewers and downstream steps (planning, running, logbook) know where everything
is and can map it back to the paper.

## Contents

1. [Project layout](#project-layout)
2. [config.yaml schema](#configyaml-schema)
3. [Per-file responsibilities](#per-file-responsibilities)
4. [TRACE.md format](#tracemd-format)
5. [Determinism and environment](#determinism-and-environment)

## Project layout

```
experiments/<method>/
├── config.yaml
├── model.py
├── losses.py          # + ops.py if the paper defines novel operators
├── data.py
├── train.py
├── eval.py
├── requirements.txt
├── README.md
└── TRACE.md
```

Use one project per distinct method/variant. Ablations that only toggle a config
value reuse the same project with a different `config.yaml`.

## config.yaml schema

Every hyperparameter is a value **plus provenance**. This is what lets a reader see
which numbers are the authors' and which are yours.

```yaml
meta:
  paper: "arXiv:XXXX.XXXXX"
  method: "ResNet-56 + label smoothing"
  framework: "pytorch"
model:
  arch: {name: resnet56, num_classes: 10}
optim:
  name: {value: sgd, source: "S3.1", status: stated}
  lr:   {value: 0.1,  source: "Table 5", status: stated}
  momentum: {value: 0.9, source: null, status: assumed}   # A-1
  weight_decay: {value: 5.0e-4, source: "Table 5", status: stated}
schedule:
  name: {value: cosine, source: "S3.1", status: stated}
  epochs: {value: 200, source: "S3.1", status: stated}
data:
  dataset: {value: cifar10, source: "S4", status: stated}
  augment: {value: [random_crop, hflip], source: null, status: assumed}  # A-3
train:
  batch_size: {value: 128, source: "Table 5", status: stated}
  seeds: {value: [0, 1, 2], source: null, status: assumed}  # A-5
loss:
  name: {value: label_smoothing_ce, source: "eq 3", status: stated}
  epsilon: {value: 0.1, source: "eq 3", status: stated}
```

Rules:
- `status` is `stated` (paper gives it, with `source`) or `assumed` (your choice; the
  matching assumptions-ledger id in a comment).
- Anything `assumed` and high-leverage should be trivial to sweep — keep it a scalar
  here, not buried in code.

## Per-file responsibilities

- **model.py** — the architecture only. Module/class names mirror the paper's naming.
  No training logic. Comment each block with its source (`# Fig 2, residual block`).
- **losses.py / ops.py** — one function per equation, paper notation preserved, each
  headed by the equation id and the LaTeX it implements. Pure functions where possible
  so they can be unit-checked against hand-computed values.
- **data.py** — dataset construction, the exact split used by the tested claim, and
  preprocessing/augmentation. Note where the split or augmentation was assumed.
- **train.py** — the procedure. If the paper has `Algorithm N`, mirror it step for
  step and cite line numbers (`# Alg 1, line 4`). Reads everything from `config.yaml`;
  no magic constants.
- **eval.py** — computes the *exact* metric the claim is about (same split, same
  averaging: best-of-N vs mean-over-seeds). A reconstruction that reports a slightly
  different metric can't validate the claim.
- **README.md** — one-paragraph what-this-is, the run command, and a "specified vs
  assumed" summary.

## TRACE.md format

The paper ↔ code map. One row per meaningful code unit.

```
| code unit                 | paper source        | notes                          |
|---------------------------|---------------------|--------------------------------|
| model.ResNet56            | Fig 2, S3.1         | 56 layers, 3 stages            |
| losses.label_smoothing_ce | eq 3                | epsilon from eq 3              |
| train.cosine_schedule     | S3.1                | epochs stated, warmup assumed A-6 |
| eval.top1                 | S4, Table 1         | mean over seeds (paper: single run) |
```

If a code unit has **no** paper source, it is either an assumption (link the ledger
id) or scaffolding — say which. Nothing in the reconstruction should be unexplained.

## Determinism and environment

- Set seeds for Python, NumPy, and the framework; enable deterministic kernels where
  available; log the actual seed used per run.
- Pin `requirements.txt` (exact versions) and record hardware (GPU model, CUDA) in the
  run log — these are common sources of a reproduced-vs-reported gap.
- Provide a smoke config (1 epoch, tiny subset) alongside the full config so the whole
  pipeline can be exercised for near-zero compute before any real run.
