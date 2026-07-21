---
name: trackio-logbook
description: >
  Publish a reproduction as a Trackio logbook — one page per claim — for the ICML
  agent-reproduction challenge or any public reproduction trail. Use when the user
  says "publish the logbook", "log this to Trackio", "submit to the challenge", or
  "write up the reproduction for the leaderboard". Handles logbook structure,
  per-claim pages, metric logging, and the publish step. Run last, after
  discrepancy-analysis produces verdicts.
---

# Trackio Logbook

Package the reproduction trail so it's verifiable by a human and by the challenge's
automated Logbook Judge. The logbook is the deliverable — a reader should be able to
follow your reasoning, see your runs, and redo them.

## Setup

Confirm the user has authenticated and installed Trackio:

```bash
hf auth login                     # token needs write access to create repos
pip install --upgrade trackio
trackio skills add --claude       # or --cursor / --codex / --opencode / --pi
```

Do not run `hf auth login` for the user or handle their token — prompt them to do it.

## One page per claim

The challenge rewards a claim-by-claim trail, so mirror your claim ledger: one
logbook page per claim where practical.

```bash
trackio logbook open --title "Repro C-03: ResNet-56 + method on CIFAR-10"
```

Each claim page should contain, in order:

1. **The claim** — verbatim statement, tier, and the reported value with its source
   (`Table 2 r3`).
2. **What the paper specified vs what you assumed** — pull the relevant rows from
   `assumptions.md`, flagging high-leverage ones. This is what lets a reader judge
   your reproduction fairly.
3. **The experiment** — design, seeds, dataset/split, environment (pinned versions,
   hardware), and the config. Link the code in `experiments/C-03/`.
4. **Metrics** — log runs so the curves and final numbers render in the logbook
   (see below).
5. **The verdict** — the outcome class, reproduced-vs-reported comparison, and the
   attribution of any gap, copied faithfully from `findings.md`.
6. **Failures and dead ends** — what didn't work and why. The judge and human
   reviewers value honest negative detail; it's evidence the trail is real.

## Logging metrics

Stream metrics during runs so they appear in the logbook rather than pasting numbers
after the fact:

```python
import trackio
run = trackio.init(project="repro-C-03", config={"seed": 0, "lr": 0.1})
for epoch in range(epochs):
    trackio.log({"epoch": epoch, "test_top1": acc, "train_loss": loss})
trackio.finish()
```

Log the reported target as a constant line or annotation where the plotting allows,
so the reader sees reproduced-vs-reported at a glance.

## Publish

```bash
trackio logbook publish <your-username>/<paper-id>
```

Before publishing, confirm with the user — publishing is public. Check the current
challenge rules (dates, per-day space limits, credit status) on the challenge board,
since these change; don't assume the numbers in an old announcement still hold.

## Quality bar for the Logbook Judge and reviewers

- Every claimed verdict is backed by a linked, runnable experiment.
- Environment is pinned well enough that another agent could rerun it.
- Assumptions are explicit; no silent hyperparameter choices.
- Language about discrepancies is evidential and neutral — outcomes and attributions,
  never accusations. (Final placements are confirmed by human organizers reviewing
  the actual logbooks, so a careful, honest trail matters more than a leaderboard
  point.)
- A one-paragraph summary at the top: what reproduced, what didn't, and the single
  most important caveat.
