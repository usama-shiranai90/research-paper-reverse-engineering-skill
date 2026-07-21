---
name: discrepancy-analysis
description: >
  Compare reproduced results against a paper's reported results, classify each
  claim's outcome, and surface internal-consistency issues as evidence. Use after
  runs complete, when the user asks "do the numbers match", "why doesn't my result
  match the paper", "are these reported statistics even possible", or "write up what
  we found". Produces per-claim verdicts with confidence levels. Frames discrepancies
  as evidence requiring interpretation — never as accusations of misconduct.
---

# Discrepancy Analysis

Compare what you got to what the paper reported, and say clearly what that
comparison does and does not license you to conclude. The default posture is humble:
a mismatch usually says something about *your* reproduction as much as about *their*
paper.

## Classify each claim

Using the reproduced numbers and the claim's stated success criterion:

- `REPRODUCED` — reproduced value matches reported within stated/estimated
  uncertainty.
- `PARTIALLY REPRODUCED` — same direction and roughly the right magnitude, but
  outside the tolerance (e.g. within 1 pt but the paper's number is outside your seed
  spread).
- `NOT REPRODUCED` — reproduced value contradicts the claim (wrong direction, or a
  margin the paper's thesis depends on evaporates).
- `INCONCLUSIVE (under-specified)` — the method couldn't be pinned to one
  implementation; outcome depends on assumptions you couldn't resolve.
- `INCONCLUSIVE (compute-limited)` — you ran a proxy or too few seeds to decide.
- `CANNOT ATTEMPT` — required data/checkpoint was unavailable.

## Attribute the gap before interpreting it

When a number doesn't match, walk the ladder of likely causes **from most to least
mundane** and record which you ruled out:

1. **Your bug** — re-check the metric wiring, data split, and eval code first. Most
   first-pass gaps are here.
2. **Assumptions** — which high-leverage entries in `assumptions.md` could explain
   the gap? Where cheap, test the top candidate.
3. **Stochasticity** — seed variance, especially for single-run reported numbers.
   Report your mean ± std against their point estimate.
4. **Environment** — library/CUDA/hardware differences, dataset revision.
5. **Reporting convention** — "best of N" vs mean, different split, metric variant.
6. **Genuine error in the paper** — only after 1–5 are addressed.

Write the attribution explicitly per claim. "NOT REPRODUCED; gap most consistent with
unstated data augmentation (A-3), which alone closes ~2 of the 3 pt" is a useful
finding. "The authors faked it" is not — you cannot observe intent, and asserting it
is both wrong and harmful.

## Internal-consistency checks (evidence, not verdicts)

Independent of your reproduction, a paper's *reported* numbers can be checked for
internal consistency — means that are arithmetically impossible for the stated sample
size, standard deviations that can't arise from the reported scale, totals that don't
add up. These are legitimate, well-established metascience tools. See
`references/integrity-checks.md` for the specific checks and how to run them.

Rules for reporting these:

- Report a **flag**, not a conclusion: "the reported mean 3.24 is not achievable from
  17 integer responses (GRIM); nearest achievable values are 3.235 and 3.294." State
  the math; stop there.
- Consider benign explanations explicitly: rounding conventions, excluded
  participants, a typo, a different n than you assumed.
- Never aggregate flags into an accusation. A pattern of anomalies is something a
  human editor or integrity officer evaluates — your job ends at documenting each
  one with its arithmetic.

## Write findings

Per claim, in `findings.md`:

```
C-03 (central) — PARTIALLY REPRODUCED  [confidence: medium]
  Reported:   94.2%  (Table 2, single run)
  Reproduced: 93.6% ± 0.3  (n=3, seeds 0/1/2)
  Gap:        0.6 pt; paper's value above our spread.
  Attribution: consistent with favorable-seed reporting or unstated augmentation
               (A-3). Ruled out metric bug (smoke test C-03-smoke passes) and split
               error (verified test split n=10000).
  Evidence:   experiments/C-03/  (logs, config, metrics)
```

Confidence reflects how much you'd bet on your own reproduction, given seeds run,
assumptions resolved, and smoke tests passed — not how much you doubt the authors.

## Tone

Be precise, quantitative, and neutral. You are producing evidence for the scientific
record. The most valuable output is often "reproduces cleanly" or "reproduces once
you supply the three details the paper omitted" — de-risking honest work is as
valuable as flagging problems. If a genuinely serious integrity concern emerges,
present the arithmetic and recommend the user raise it through the venue's or
journal's established channels; do not publish an accusation.
