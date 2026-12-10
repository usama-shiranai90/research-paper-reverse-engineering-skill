# Phase 4: Statistical and reporting forensics

These are established metascience checks of whether the *reported* numbers are
internally consistent. They test arithmetic, not honesty. Every flag states the
inputs, the arithmetic, and the benign explanations alongside it. Run the
computations in code when there is more than a handful. Keep the script and its
output in `audit/stats-checks/`.

## Contents

1. [Table arithmetic](#table-arithmetic)
2. [Means, SDs, and n (GRIM, GRIMMER, SPRITE)](#means-sds-and-n)
3. [Test statistics and p-values](#test-statistics-and-p-values)
4. [Intervals and error bars](#intervals-and-error-bars)
5. [Significance claims without tests](#significance-claims-without-tests)
6. [Seeds and variance in ML results](#seeds-and-variance-in-ml-results)
7. [Duplicated and too-regular numbers](#duplicated-and-too-regular-numbers)
8. [Weak signals](#weak-signals)
9. [How to report](#how-to-report)

## Table arithmetic

- Reported means equal the mean of the per-run or per-seed values when both are
  given (allow rounding at the reported precision).
- Deltas in the text equal the differences in the tables ("+0.8 pt" vs 93.8−93.0).
- Subgroup sizes sum to the total; percentages sum to about 100.
- Weighted averages (e.g. "average over 8 tasks") recompute from the per-task
  numbers. Check whether the average is macro or micro, and whether the paper says.
- Numbers that appear in more than one place (abstract, text, table, figure label,
  appendix) agree.
- "Best" markers (bold) are actually on the best value in their column, with ties
  handled honestly.

## Means, SDs, and n

**GRIM.** For data on an integer scale (counts, Likert items) with `N` responses
and `q` items per response, the true mean is `k/(N*q)` for some integer `k`. A
reported mean `m` given to `d` decimals is GRIM-consistent if some integer `k`
satisfies `round(k/(N*q), d) == m`. Check `k = floor(m*N*q)` and `k+1` with both
round-half-up and round-half-even. Only meaningful when `N*q < 10^d`; otherwise
every value is achievable.

Worked example, N=17, single item, 2 decimals:

- Reported 3.24: 3.24×17 = 55.08; 55/17 = 3.2353 → 3.24. **Consistent.**
- Reported 3.27: 3.27×17 = 55.59; 55/17 = 3.2353 → 3.24 and 56/17 = 3.2941 →
  3.29. Nothing rounds to 3.27. **Inconsistent.**

Flag form: "Table 3, group A: mean 3.27 with N=17 is not GRIM-consistent; the
nearest achievable means are 3.24 (55/17) and 3.29 (56/17)." Show the rounding.
Many apparent GRIM failures turn out to be rounding-convention artifacts or an N
that differs from the one you assumed.

**GRIMMER.** Extends GRIM to the SD. For integer data with given `N` and an
achievable mean, the sum of squares must be an integer with matching parity
constraints. Recompute the range of SDs consistent with the rounded mean and SD,
and check the reported SD falls in it. Apply only with integer data and small N.

**SPRITE-style reconstruction.** For small integer-scale samples, search for any
dataset with the stated N, mean, SD, and scale bounds. If none exists, the
combination is impossible. If the only possible datasets are bizarre (all values
at the extremes), that is a `note`.

**Range checks.** A mean outside the scale's range, or an SD larger than the
maximum possible for the range, is impossible. The population SD can be at most
`(max−min)/2`; papers usually report the sample SD, whose maximum is
`(max−min)/2 × sqrt(n/(n−1))`. Use the sample bound unless the paper says
otherwise, or small samples will be flagged wrongly.

## Test statistics and p-values

Recompute p from the reported statistic and degrees of freedom (statcheck-style):

- `t(df)`: two-tailed `p = 2*(1 − T_df(|t|))`
- `F(df1, df2)`: `p = 1 − F_{df1,df2}(F)`
- `χ²(df)`: `p = 1 − χ²_df(x)`
- `r` with n: `t = r*sqrt((n−2)/(1−r²))`, df = n−2
- `z`: `p = 2*(1 − Φ(|z|))`

Allow for rounding of the statistic: recompute with the statistic at both ends of
its rounding interval. Classify:

- consistent;
- inconsistent but not decision-changing (`minor`);
- **decision-changing**: crosses the stated α in the direction that favors the
  claim (`major`, or `critical` if a central claim rests on it).

Benign causes: one- vs two-tailed test, corrected df (Welch), a typo in the
statistic, a different test than named.

Also check: the df matches the stated n (a t-test on n=40 per group has df=78,
not 98); the named test fits the design (a paired test on unpaired data, or
parametric tests on 3 seeds with claims of p<0.001).

## Intervals and error bars

- A 95% CI for a mean ≈ mean ± t_{n−1,0.975}·SE. Back out the SE and check it
  against the reported SD and n (`SE = SD/sqrt(n)`).
- Error bars must say what they are: SD, SE, CI, or min/max over seeds. Unlabeled
  error bars are a `minor` flag. Calling SE "variance" or SD "CI" is a reporting
  error that changes interpretation.
- Overlapping 95% CIs do not prove "no difference", and non-overlapping SE bars do
  not prove a significant one. Flag inferential claims built on either.

## Significance claims without tests

"Significantly better", "consistently outperforms", or "robust improvement" with
no test, interval, or variance is a claim the evidence does not license. Severity
depends on the margin relative to plausible noise: `major` for a central claim
whose margin is within typical seed variance for that benchmark, `minor` otherwise.

## Seeds and variance in ML results

- Is the number of runs stated? Is the aggregation (best, mean, median) stated?
- Best-of-N reported against baselines' mean-of-N (or single runs) is an unequal
  comparison (`major` if central).
- With per-seed numbers: is the reported improvement larger than the seed spread?
  A 0.3 pt gain with seed SD 0.4 is not an established improvement.
- Very low variance across seeds compared with what is normal for that benchmark
  is a `note` (it can come from shared initialization or from data-order-only
  seeds; ask which).
- Multiple comparisons: many datasets, metrics, or ablations tested with only the
  favorable ones discussed. Count what was run vs what is emphasized.

## Duplicated and too-regular numbers

- The same multi-digit value, or the same row of values, appearing for different
  conditions, datasets, or models (copy-paste across tables) is `major` unless the
  conditions are actually identical.
- Identical SDs across many conditions.
- Results that change between versions (arXiv v1 → v2) with no explanation.
- A baseline's number that differs from the number reported in the baseline's own
  paper under the claimed-same setup, with no explanation. Check the cited paper.

## Weak signals

Use these only as `note`, never alone as grounds for a higher severity:

- **Terminal-digit uniformity**: last digits of many independently measured
  values should be roughly uniform. It needs dozens of values to mean anything.
  Run a χ² test and report p, with its weakness stated.
- **Benford's law**: applies only to quantities that span several orders of
  magnitude. Most ML metrics do not. Usually do not run it.
- Effect sizes far beyond what the field typically sees.

## How to report

For every check, in `audit/stats.md`:

1. The check, the inputs with their source location, and the arithmetic.
2. The result, and whether it is decision-changing.
3. The benign explanations that would resolve it.
4. Stop there. Do not add up flags into a statement about intent.

A single audit cannot establish misconduct. It can produce a clear, checkable
record that the authors, the venue, or a research-integrity office can act on.
