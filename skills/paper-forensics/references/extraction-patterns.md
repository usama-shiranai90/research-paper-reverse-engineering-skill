# Extraction patterns: reading a method out of a paper

How to pull each reconstruction target out of a paper. These are heuristics, not
rules — always prefer released pseudocode or LaTeX source over inference.

## Contents

1. [Architecture](#architecture)
2. [Mathematics](#mathematics)
3. [Hyperparameters](#hyperparameters)
4. [Algorithm / procedure](#algorithm--procedure)
5. [Theory-only papers](#theory-only-papers)
6. [Common traps](#common-traps)

## Architecture

Where it lives: an architecture **figure**, the method section prose, and dimension
tables. The figure is often the most complete source — open it and read it.

- From a figure: identify blocks, their order, repetition (`xN`), skip/residual
  connections, and where dimensions change. A text-based SVG can be parsed for exact
  labels; a raster figure must be read visually and its dimensions cross-checked
  against the text.
- From prose: layer types (conv/attention/MLP), widths/depths, normalization
  (Batch/Layer/RMS), activations, and how components compose.
- Resolve shapes end to end: input shape → each block → output/logits. If a stated
  dimension and a figure disagree, record both (internal-consistency signal) and pick
  the one the equations require.
- Record it as A-* items in `method-spec.md`; in a reconstruction, the model file uses module names mirroring the paper. Comment each block
  with its source (`# Fig 2, stage 2, x9`).

## Mathematics

- **Objectives / losses**: find the loss equation(s); implement one function each,
  preserving symbols. Head each with the equation id and its LaTeX.
- **Novel operators**: attention variants, gating, custom kernels, normalizers —
  record as L-* items; in a reconstruction implement them in `ops`, and where feasible add a tiny unit check against a
  hand-computed value so the translation is verified, not just plausible.
- **Optimization / update rules**: if the paper defines a custom update (not a stock
  optimizer), implement it explicitly rather than reaching for a stock optimizer.
- Keep numerical-stability details the paper mentions (eps, clamping, log-sum-exp);
  their absence is a frequent cause of "works in the paper, NaNs for me".

## Hyperparameters

Hunt in this order: a dedicated hyperparameter/settings table → the appendix →
implementation-details paragraph → figure captions → prose. Capture optimizer, LR +
schedule + warmup, batch size, epochs/steps, weight decay, dropout, init, augmentation,
seeds, and any method-specific constant (temperature, ε, λ weights).

Every value becomes an H-* item marked `stated` (with `source`) or `unspecified`
(with an `assumptions.md` id). "Standard settings" / "as in [ref]" means chase the reference and
record which specific setting you adopted — that citation-following is itself part of
the reverse engineering.

## Algorithm / procedure

- If there's an `Algorithm N` box, record each line as a P-* item and mirror it in the training code, citing line
  numbers. This is the cleanest possible spec — use it verbatim.
- Otherwise assemble the loop from prose: data flow, when the loss is computed, update
  frequency, any staged/alternating training, EMA, early stopping.
- The paper's actual contribution usually lives here (the one trick the paper is
  *about*). Make sure that trick is explicit and isolated in the code, not blended
  into boilerplate, so a reader can see exactly what's being validated.

## Theory-only papers

No experiments doesn't mean nothing to reconstruct:

- Encode key definitions and the main bound/identity as executable functions.
- Write numerical checks: sample inputs and verify the claimed inequality/bound holds,
  or simulate the setting a lemma describes and confirm the predicted behavior.
- Be explicit in the README that numerical checks *support* but do not *prove* a
  theorem; a failed check, though, is a strong signal something is off in the statement
  or your reading of it.

## Common traps

- **Best-vs-mean reporting**: match the evaluation to how the paper reported (single best
  run vs mean over seeds); mismatching this manufactures a fake discrepancy.
- **Silent data leakage / wrong split**: reconstruct the exact train/val/test split
  the claim uses.
- **Dataset revision drift**: note the dataset version; benchmarks change.
- **Undefined symbols**: a symbol used but never defined is an assumption — log it,
  don't guess silently.
- **Figure caption vs plot**: if the caption claims more than the plot shows, record
  it as a phase 5 flag rather than "fixing" it.
