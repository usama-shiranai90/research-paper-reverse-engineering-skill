# Phase 8: Reproduction runs (deep mode, approved only)

Compute is the scarcest resource in an audit. Spend it where a run moves a central
claim to a verdict that reading and arithmetic could not reach.

## Plan before running

Write `runs/plan.md` with one entry per claim you intend to test:

```
Claim C-03 (central): label smoothing improves top-1 by 0.8 pt on CIFAR-10
  question:  Is the improvement larger than seed variance under the paper's recipe?
  code:      repo @ <sha> with config X  |  reconstruction/<method>
  design:    baseline vs method, same recipe, seeds {0,1,2}
  metric:    top-1, CIFAR-10 test, final checkpoint (E-2 per paper/code)
  success:   SUPPORTED if mean gain ≥ 0.8 − 1 SD of the difference and > 0
  est cost:  0.4 GPU-h/run × 3 seeds × 2 arms ≈ 2.4 GPU-h
  downloads: CIFAR-10 (~170 MB)
```

Order by information per unit of compute:

1. **Smoke tests** (near-zero cost): the whole path on a tiny subset. Catches
   wiring bugs in your setup before they look like discrepancies in the paper.
2. **Discriminating runs for critical flags**: e.g. rerun with a proper validation
   split to measure how much test-set selection inflated the result. These change
   the rating most.
3. **Central, low-risk claims.**
4. **Roots of `depends_on` before dependents.**
5. **Sensitivity checks** on the single highest-leverage assumption, only where a
   central result came out marginal.
6. **Expensive or blocked claims last**, and only with explicit approval. Often
   the right result is `NOT CHECKED (compute)` with the reason.

Sum the estimated cost and show it to the user against their budget before
spending any of it. If it exceeds the budget, propose specific cuts and what
confidence they cost.

Scaled-down proxies (a smaller dataset or model) can test the *direction* of a
claim; label them as proxies, because they support a weaker statement than the
original.

## Run discipline

- One directory per run: `runs/<claim>-<variant>-s<seed>/` with the exact
  command, the resolved config, environment (`pip freeze`/lockfile, framework and
  CUDA versions, GPU model), seed, stdout/stderr, raw metrics, and exit status.
- Fix seeds, enable deterministic kernels where available.
- When a run fails, record why before retrying. After three failures of the same
  kind with no new information, stop and report.
- Never edit the authors' code in place. Keep any change as a patch file in the
  run directory.

## Interpreting results

Walk the causes of a gap from most to least mundane and record which you ruled
out:

1. **Your setup** — metric wiring, split, evaluation code. Most first-pass gaps
   are here.
2. **Assumptions** — which high-leverage entries in `assumptions.md` could
   explain it? Test the top candidate if it is cheap.
3. **Stochasticity** — your mean ± SD over seeds against their point estimate.
4. **Environment** — library, CUDA, hardware, dataset version.
5. **Reporting convention** — best vs mean, split, metric variant.
6. **A problem in the paper or the code** — only after 1–5 are addressed.

Write the attribution explicitly per claim: "gap is 0.6 pt; consistent with
unstated augmentation (AS-3), which closes 0.4 pt when added; metric bug ruled
out by the smoke check on a hand-labeled batch."
