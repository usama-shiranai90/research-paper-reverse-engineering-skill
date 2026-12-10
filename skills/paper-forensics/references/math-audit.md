# Phase 3: Mathematical audit

Check that the mathematics is internally consistent, that it says what the prose
says, and that the results rest on it as claimed. You are checking, not
re-deriving the field. Spend effort in proportion to how central each equation is.

## Contents

1. [Notation and definitions](#notation-and-definitions)
2. [Dimensions and shapes](#dimensions-and-shapes)
3. [Equation-to-prose agreement](#equation-to-prose-agreement)
4. [Derivations](#derivations)
5. [Theorems, lemmas, and bounds](#theorems-lemmas-and-bounds)
6. [Numerical spot checks](#numerical-spot-checks)
7. [Complexity and cost claims](#complexity-and-cost-claims)
8. [Reporting](#reporting)

## Notation and definitions

- Every symbol in a central equation is defined before or right after its use.
  List undefined symbols. Each one is an `assumptions.md` entry and, if central, a
  `minor` or `major` flag.
- The same symbol does not mean two things (e.g. `d` as dimension and as
  distance), and one quantity does not have two symbols.
- Indices are consistent: sums run over the stated range; the batch, time, and
  class indices are not mixed.

## Dimensions and shapes

- Walk every central equation with concrete shapes, e.g. `B=2, d=4, K=3`. Matrix
  products must conform; reductions must reduce over the axis the text says.
- Units and scales: a probability lies in [0,1]; a loss described as a KL is
  non-negative; a normalization makes rows sum to 1 where claimed.
- Architecture shapes in `method-spec.md` (A-*) must chain end to end, from input
  to logits. A broken chain is a spec inconsistency. Record both versions.

## Equation-to-prose agreement

- The prose says "we minimize X" and the equation minimizes X (sign errors,
  max vs min, missing negation in a log-likelihood).
- Described hyperparameter roles match the equation (λ weights the term the text
  says it weights; temperature divides, not multiplies, if so described).
- An algorithm box matches the equations it cites (same update, same order).

## Derivations

For each derivation a central claim relies on:

- Check each step's justification (linearity, Jensen, Cauchy-Schwarz, a cited
  lemma). Name the step that fails, if any.
- Check boundary and limiting cases: λ→0 recovers the baseline; ε=0 removes
  smoothing; T→0 gives argmax. A proposed "generalization" must reduce to what it
  generalizes.
- If a step is only asserted ("it is easy to see"), try it on a small case. If you
  cannot make it work, flag it as `note` ("could not verify step k"), not as an
  error.

## Theorems, lemmas, and bounds

- List each theorem's assumptions (convexity, Lipschitz constants, bounded
  gradients, i.i.d. data, step-size conditions).
- Check whether the experiments satisfy them. A convergence theorem for convex
  losses used to justify a deep network is common. Note it as a gap between theory
  and practice (`minor` or `note`). It is `major` only if the paper claims the
  theorem *guarantees* the empirical result.
- Check that constants in the bound are not hidden in ways that make it vacuous
  (a generalization bound larger than 1 for a 0-1 loss at realistic n).
- Check that the cited lemma says what is used. Look at the cited paper's
  statement when it is accessible.

## Numerical spot checks

When an identity, closed form, gradient, or bound is checkable, check it
numerically with a short script in whatever language is available:

- Closed-form vs brute force on a tiny instance.
- Analytic gradient vs finite differences (relative error under about 1e-5 in
  float64).
- A bound evaluated on random instances: report the fraction of violations and the
  worst case.

Keep these scripts in `audit/math-checks/` with their output. A passed check
supports but does not prove a statement. A failed check is strong evidence of a
problem in the statement or in your reading. Re-read the statement before flagging.

## Complexity and cost claims

- Recompute stated parameter counts from the architecture spec. A mismatch of
  more than about 2% on a central model is `major` unless explained (embedding
  tying, bias terms).
- Recompute FLOPs or asymptotic complexity where the paper's contribution is
  efficiency.
- Check that reported speedups compare the same hardware, batch size, and
  precision.

## Reporting

`audit/math.md`: one section per checked equation, derivation, or theorem, each
with status `verified | verified numerically | could not verify | inconsistent`,
the work shown, and links to flags. Raise flags in `flags.jsonl` with phase `math`.
