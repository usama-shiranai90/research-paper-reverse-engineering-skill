# Internal-consistency checks

These are established metascience tools for checking whether a paper's *reported*
statistics are internally consistent. They test arithmetic, not honesty. Every flag
is a prompt for a human to look closer, and every flag has benign explanations that
must be stated alongside it.

## GRIM (Granularity-Related Inconsistency of Means)

For a mean of integer-valued responses from N items, only certain decimal values are
achievable (mean = k/N for integer k). A reported mean that isn't achievable for the
stated N is inconsistent.

- Applies to: means of Likert / count / integer data with known, small N.
- Flag form: "reported mean 3.24 with N=17 is not GRIM-consistent; achievable values
  bracketing it are 3.235 (55/17) and 3.294 (56/17)."
- Benign causes: excluded/missing participants changing the true N, rounding, a typo,
  or the measure not actually being integer-valued.

## GRIMMER

Extends GRIM to standard deviations / variances: for integer data with a given N and
mean, only certain SDs are possible. A reported SD outside that set is inconsistent.
Same reporting discipline and same benign causes as GRIM.

## Test-statistic / p-value recomputation (statcheck-style)

Recompute p-values from the reported test statistic and degrees of freedom
(t, F, chi-square, r) and compare to the reported p.

- Flag form: "reported t(48) = 2.10, p < .01; recomputed two-tailed p ≈ .041 —
  inconsistent with p < .01."
- Distinguish a **decision-changing** inconsistency (crosses the significance
  threshold) from a harmless rounding difference.
- Benign causes: one-vs-two-tailed tests, rounding of the statistic, corrected df,
  or a reporting typo.

## Arithmetic / accounting checks

- Group sizes that don't sum to the reported total.
- Percentages that don't sum to ~100 (allowing for rounding).
- A weighted average that can't be produced from the reported subgroup values.
- Confidence intervals inconsistent with the reported mean and SE.

## Distributional plausibility (weak signal — use with care)

- Means far outside the possible range of the scale.
- Standard deviations near zero implying near-impossible agreement.
- Reported effect sizes implausibly large for the field/design.

Treat these as *questions to ask*, not evidence — they have many innocent causes and
are easy to over-read.

## How to report any of these

1. State the check, the inputs you used, and the arithmetic result.
2. State the discrepancy precisely and whether it is decision-changing.
3. List the benign explanations that would resolve it.
4. Stop. Do not tally flags into a judgment of misconduct, and do not name intent.

A single reproduction cannot establish fraud. What it can do is produce a clear,
checkable record that a human — a co-author, reviewer, editor, or research-integrity
office — can act on through proper channels. That record, made carefully and fairly,
is the entire value of this step.
