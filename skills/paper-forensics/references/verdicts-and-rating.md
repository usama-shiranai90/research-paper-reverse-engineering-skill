# Phase 9: Per-claim verdicts and the paper's credibility rating

## Contents

1. [Per-claim verdicts](#per-claim-verdicts)
2. [Confidence](#confidence)
3. [The credibility rating (A–E)](#the-credibility-rating-ae)
4. [What the rating is and is not](#what-the-rating-is-and-is-not)
5. [findings.md format](#findingsmd-format)

## Per-claim verdicts

Each claim in `claims.jsonl` gets exactly one outcome:

| Outcome | Meaning |
|---|---|
| `SUPPORTED` | All checks that apply passed. If runs were done, the reproduced value matches within the stated or estimated uncertainty. |
| `PARTIALLY SUPPORTED` | Same direction and roughly the right size, but with an open `major` flag, or the reproduced value falls outside the tolerance. |
| `NOT SUPPORTED` | The evidence contradicts the claim: an impossible number, code that does something materially different from what produced the claim, a run that reverses the direction, or a margin that disappears once a flagged problem is fixed. |
| `INCONCLUSIVE (under-specified)` | The paper cannot be pinned to one implementation and the outcome depends on that choice. |
| `INCONCLUSIVE (evidence missing)` | Code, data, or checkpoints needed to check it are unavailable. |
| `NOT CHECKED` | Out of scope, budget, or depth for this audit. Give the reason. |

`SUPPORTED` from reading alone ("quick" depth) means *consistent*: no problem
found. Say so in the verdict line ("SUPPORTED (consistency checks only)"). It is
not the same as reproduced.

## Confidence

`high | medium | low`. It is how much you would bet on *your* verdict, given
which checks ran, how direct the evidence is, and how many assumptions remain
open. It is not a measure of doubt about the authors.

## The credibility rating (A–E)

A paper-level summary computed from the open flags and the central-claim
verdicts. Apply the first row whose condition holds, reading from E upward:

| Rating | Label | Condition |
|---|---|---|
| **E** | **Serious integrity concerns — refer for review** | One or more open `critical` flags of type `integrity` (impossible statistics on a central result, duplicated images or data presented as different conditions, results hard-coded rather than computed), unresolved after checking benign explanations |
| **D** | **Central claims not supported** | A central claim is `NOT SUPPORTED` for methodological reasons (leakage, test-set selection, wrong model or metric), or two or more open `critical` flags of any type |
| **C** | **Significant concerns** | One open `critical` flag, or three or more open `major` flags affecting central claims, or most central claims `INCONCLUSIVE` |
| **B** | **Minor concerns** | Central claims `SUPPORTED` or `PARTIALLY SUPPORTED`; open flags are `major` on supporting claims only, or `minor` |
| **A** | **No material concerns found** | All central claims `SUPPORTED` at the depth audited; no open `critical` or `major` flags |

Always state the depth with the rating, e.g. "**B** (standard depth: code audited
statically, no runs)". A paper rated A at quick depth has only passed consistency
checks.

Flag types (the `type` field in `flags.jsonl`):

- **integrity**: the paper's own numbers or images are incompatible with the
  stated data or process (impossible statistics, duplicated data or images
  presented as different conditions, results hard-coded rather than computed).
  Only this type can lead to E.
- **methodology**: the process was real but flawed (leakage, test-set
  selection, unfair baselines, unreported tricks, missing variance). Leads to D
  or C. Most problems in published ML papers are of this type.
- **reproducibility**: code, configs, data, or details are missing, unpinned, or
  differ from the paper in ways that may be drift (a repo updated after
  publication, a missing module, a different epoch count). At most `major`. Never
  leads to E on its own: an incomplete or stale repository is the most common
  benign case.
- **reporting**: presentation and wording (unlabeled error bars, captions that
  overstate, misleading axes).

When unsure between types, choose the less serious one and say why.

## What the rating is and is not

- It rates **the evidence in this paper and repository at this commit**. It does
  not rate the authors.
- **E is a referral, not a finding of misconduct.** The correct wording is
  "evidence warrants review by the authors and the venue". Do not write "fraud",
  "fabricated", "faked", "dishonest", "manipulated" (as a description of what the
  authors did), or similar, about the authors or the paper. You may describe what
  an artifact shows: "Fig 3c and Fig 5a contain the same image region, rotated
  180°".
- Every rating line lists **what would change it**: the specific data, files,
  clarifications, or runs that would resolve the driving flags.
- If benign explanations are plausible for the driving flags, say so in the same
  paragraph as the rating.

## findings.md format

```markdown
# Findings: <paper-id>

## Rating: B — Minor concerns (standard depth; code audited statically, no runs)
Driven by: F-03 (major, supporting claim C-05), F-06 (minor).
Would change if: authors confirm the checkpoint-selection rule (F-03).

## Claims
C-01 (central) — SUPPORTED (consistency + code conformance)  [confidence: medium]
  Reported:   93.8% (Table 1 r2, mean of 3 seeds)
  Checks:     per-seed mean recomputes (93.8); config ε=0.1 matches eq 1
              (configs/ls.yaml:7@a1b2c3d); eval averages seeds (eval.py:40)
  Open flags: none
  Evidence:   audit/stats.md#t1, audit/conformance.md#L-1

C-05 (supporting) — PARTIALLY SUPPORTED  [confidence: low]
  ...

## Flags (open)
| id | severity | type | title | claims | resolution |

## Flags (withdrawn / resolved)
| id | why |
```
