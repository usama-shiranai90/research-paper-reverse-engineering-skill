---
name: claim-extraction
description: >
  Decompose a paper into atomic, individually-testable claims — the ledger that a
  claim-by-claim reproduction is built on. Use after paper-ingest, whenever the user
  wants to "reproduce the claims", "check what this paper actually asserts", "break
  the paper into testable pieces", or set up a per-claim logbook for the ICML
  reproduction challenge. Produces claims.jsonl. Always run this before
  reproduction-planning so each experiment maps to a specific claim.
---

# Claim Extraction

A paper's abstract sells one story, but reproduction happens at the level of
individual, checkable assertions. Your job is to convert prose into a ledger of
atomic claims, each of which could independently come out supported or not.

## What counts as an atomic claim

A claim is atomic when it names **one method, one condition, one metric, one number
(or direction)**. Split anything compound.

**Bad (compound):** "Our method beats baselines on CIFAR-10 and ImageNet while
training 2x faster."

**Good (atomic):**
- C-01: method > best baseline on CIFAR-10 top-1 accuracy
- C-02: method > best baseline on ImageNet top-1 accuracy
- C-03: method reaches target accuracy in ~0.5x the wall-clock of the baseline

## Classify every claim

- **central** — the paper's headline reason-for-existing. If these don't hold, the
  paper's thesis is in question. Reproduce these first.
- **supporting** — ablations and analyses that justify the central claims.
- **ancillary** — nice-to-haves, qualitative observations, related-work comparisons.

## Record the expected value precisely

For each claim, capture what "success" would look like *before* you run anything, so
you can't move the goalposts later:

- **quantitative**: the reported number, its uncertainty if given (± / CI), the
  metric, the dataset/split, and the exact source (`Table 2, row 3`).
- **comparative**: the direction and margin ("+3.1 pt over baseline B").
- **qualitative**: the observable phenomenon ("loss curves show no plasticity loss").

Also record **reproducibility risk** up front — how likely the claim is to be hard
to reproduce given what ingest found: `low` (code + data released), `medium`
(method fully specified, no code), `high` (key details missing), `blocked` (needs a
private dataset or checkpoint you can't get).

## Output: claims.jsonl

One JSON object per line. See `references/claim-schema.md` for the full field list
and worked examples. Minimal shape:

```json
{"id":"C-03","tier":"central","statement":"ResNet-56 + method reaches 94.2% top-1 on CIFAR-10","metric":"top1_accuracy","dataset":"CIFAR-10","reported":{"value":94.2,"unit":"%","uncertainty":null,"source":"Table 2 r3"},"repro_risk":"medium","depends_on":["C-01"],"notes":"seed/aug not stated"}
```

## Sanity checks before you hand off

- Every central claim in the abstract and conclusion appears in the ledger.
- No claim bundles two metrics or two datasets.
- Every `reported` value cites a real location from `structure.json`.
- Flag any claim where the abstract's phrasing is stronger than what the tables
  actually show ("state-of-the-art" vs a within-noise margin) — note it; don't
  editorialize.

Hand back the ledger path, a count by tier, and a short "reproduction priority
order" — usually central + low-risk first, blocked claims last.
