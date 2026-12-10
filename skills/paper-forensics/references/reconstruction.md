# Phase 7: Reconstruction (paper → code)

Rebuild the method from the paper so it can be inspected, compared with the
authors' code, and (if approved) run. Two things make a reconstruction worth
trusting: **traceability** (every code unit points to a location in the paper)
and the **assumptions ledger** (every detail the paper omitted, and the value
chosen).

When to do it:

- No code released: this is how the method becomes checkable at all.
- Code released but a central component looks wrong: rebuild just that component
  from the paper and compare outputs on the same inputs.
- Theory paper: encode definitions and the main bound or identity as executable
  numerical checks (see `math-audit.md`).

## Choose the stack

Use the stack the paper (or its repo) uses. For typical deep-learning papers that
is Python with PyTorch (or JAX if the paper's method is written in a functional
`vmap`/`grad` style). For a systems paper it may be C++, Rust, or Go; for a
statistics paper, R or Python. State the choice and the reason in the
reconstruction README. Do not "improve" the method; reconstruct the paper's
version. Note any variant of your own separately.

## Layout

Adapt filenames to the language, keeping the separation of concerns:

```
reconstruction/<method>/
├── config.*        # every hyperparameter with provenance
├── model.*         # architecture; names mirror the paper's modules
├── losses.* / ops.*  # one function per equation, cited by eq id
├── data.*          # dataset, split, preprocessing, augmentation
├── train.*         # the procedure; mirrors Algorithm N line by line
├── eval.*          # the exact metric and aggregation the claim uses
├── deps lockfile   # requirements.txt / environment.yml / Cargo.lock ...
├── README.md       # what it is, how to run, specified vs assumed
└── TRACE.md        # spec id ↔ code unit map
```

One project per distinct method. Ablations that only change a value reuse the
project with a different config.

## Config with provenance

Every hyperparameter is a value plus where it came from:

```yaml
optim:
  name:     {value: sgd,  spec: H-1, source: "S3", status: stated}
  lr:       {value: 0.1,  spec: H-2, source: "Table 5", status: stated}
  momentum: {value: 0.9,  spec: H-3, source: null, status: assumed}   # AS-1
loss:
  epsilon:  {value: 0.1,  spec: L-1, source: "eq 1", status: stated}
eval:
  checkpoint: {value: final_epoch, spec: E-2, source: null, status: assumed}  # AS-2
```

High-leverage assumed values stay as scalars in the config so a sensitivity check
is a one-line change.

## Per-unit rules

- **model**: architecture only. Comment each block with its source
  (`# Fig 2, stage 2, x9`). Verify the shape walk from `method-spec.md` with an
  assertion on a dummy input. Count parameters and compare with any count the paper
  states.
- **losses / ops**: one function per equation, paper notation preserved, headed
  by the equation id and its LaTeX. Pure functions where possible. Add a unit check
  against a value computed by hand on a tiny input.
- **data**: the exact split the claim uses. Note any assumed split or
  augmentation.
- **train**: if the paper has an algorithm box, mirror it line for line and cite
  line numbers. Isolate the paper's actual contribution so a reader can see exactly
  what is being tested. No magic constants; read everything from config.
- **eval**: the exact metric, split, and aggregation (best of N vs mean of N)
  the claim uses. Using a different aggregation creates a discrepancy that is not
  real.

## TRACE.md

```markdown
| code unit | spec id | paper source | notes |
|---|---|---|---|
| model.ResNet56 | A-1 | Fig 2, S3 | 3 stages x 9 blocks |
| losses.label_smoothing_ce | L-1 | eq 1 | ε from config |
| eval.top1_mean_over_seeds | E-1 | S4, Table 1 | paper: mean of 3 |
```

A code unit with no paper source is either an assumption (link its AS id) or
scaffolding (say so). Nothing should be unexplained.

## Determinism

Seed every random source; enable deterministic kernels where available; pin
dependency versions; ship a smoke config (tiny subset, one epoch) next to the full
config so the whole path can run in minutes on CPU.

## When the paper underdetermines the method

- Say so, and mark affected claims `INCONCLUSIVE (under-specified)`.
- If two or three readings are plausible, implement each and report the range of
  outcomes. "The claim holds under only one of three plausible readings of eq 5" is
  an important finding.
- Many high-leverage unspecified details is a reproducibility flag about the paper
  (see `claims-and-method-spec.md`), not an integrity flag.

## Comparing with the authors' code

When both exist, run the same tiny input through the reconstruction's component and
the repo's component (approved execution only) and compare outputs. Agreement
supports the conformance row; disagreement pinpoints which side departs from the
paper. Cite both.
