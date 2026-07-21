---
name: reproduction-planning
description: >
  Turn a claim ledger into a compute-budgeted experiment plan — the minimal set of
  runs that will move each claim from unknown to a verdict. Use after
  claim-extraction and method-reconstruction, when the user asks "what experiments do
  we need", "plan the reproduction", "what's the cheapest way to test these claims",
  or is working within limited GPU credits (as in the ICML challenge). Produces a
  per-claim experiment plan with cost estimates and a run order.
---

# Reproduction Planning

Reproduction is an economics problem: you have limited compute and many claims. Plan
so that each dollar of compute buys the most claim-resolving information.

## Per-claim experiment spec

For every claim you intend to test, write the minimal experiment:

```
Claim C-03
  question:   Does ResNet-56 + method reach 94.2% top-1 on CIFAR-10?
  design:     train ResNet-56 + method on CIFAR-10, our recipe (see assumptions)
  metric:     top1_accuracy on test split
  seeds:      {0,1,2}   # so we can report mean ± std vs a single reported number
  controls:   also train the stated baseline under the SAME recipe
  success:    reproduced if reported value within our seed spread;
              partial if within 1pt but outside spread; not-reproduced otherwise
  est_cost:   ~0.4 GPU-hr/run x 3 seeds x 2 conditions = ~2.4 GPU-hr
  artifacts:  CIFAR-10 (auto-download, ~170MB)
```

## Sequencing: information per compute-dollar

Order runs so early cheap runs de-risk expensive ones:

1. **Smoke tests first** (near-zero cost): 1 epoch / tiny subset, per claim, to prove
   the pipeline runs and the metric is wired correctly. Catches most bugs before you
   spend real compute.
2. **Central + low-risk claims next.** Highest value, most likely to succeed —
   establishes whether the paper's core holds.
3. **Claims that others depend on** (`depends_on` roots) before their dependents. No
   point testing an ablation if the base result didn't reproduce.
4. **High-leverage sensitivity checks** only where a central claim came out marginal
   — vary the one assumption most likely to explain the gap.
5. **Blocked / expensive claims last**, and only after asking the user whether the
   budget is worth it. Often the right call is to report `CANNOT ATTEMPT` with the
   reason rather than burn the budget.

## Budgeting

- Estimate cost per claim in GPU-hours *before* running, and sum it. Compare against
  the user's actual budget (e.g. the challenge's GPU-credit allocation).
- If the plan exceeds budget, propose cuts explicitly: which claims you'd drop, and
  what confidence is lost. Let the user decide — don't silently skip.
- Prefer scaled-down faithful proxies when a claim's *direction* is what matters
  (e.g. CIFAR-10 instead of ImageNet to test whether an ablation hurts) — but label
  them clearly as proxies; a proxy supports a weaker claim than the original.

## Guardrails

- Confirm dataset licenses/access before planning a download.
- Get explicit user sign-off before the plan spends significant compute or downloads
  large datasets.
- Write the plan to `experiments/plan.md` so runs and logbook pages can reference it.

## Output

`experiments/plan.md`: the per-claim specs, the run order with rationale, the total
estimated cost against budget, and an explicit "what we're choosing not to run and
why" section.
