# Phase 6: Code audit (paper ↔ repository conformance)

Answer one question with evidence: **does the released code implement what the
paper describes, and can it produce the paper's numbers?** Work statically by
default. Executing the authors' code is a gated step (see
`workspace-and-gates.md`).

## Contents

1. [Fetch and pin](#fetch-and-pin)
2. [Inventory](#inventory)
3. [Locate the entry points](#locate-the-entry-points)
4. [The conformance matrix](#the-conformance-matrix)
5. [Leakage and evaluation-integrity hunt](#leakage-and-evaluation-integrity-hunt)
6. [Hard-coded and pre-computed results](#hard-coded-and-pre-computed-results)
7. [Can the tables be regenerated?](#can-the-tables-be-regenerated)
8. [Repository history](#repository-history)
9. [Optional execution (gated)](#optional-execution-gated)
10. [Reporting](#reporting)

## Fetch and pin

1. Find the URL: the user's message, then the paper (`structure.json` artifacts),
   then the paper's project page. Do not guess repo names from search results
   without telling the user, because a repo with a similar name may belong to
   someone else. Confirm the repo is linked from the paper or by its authors.
2. Clone shallowly into the workspace, read-only by intent:

   ```bash
   git clone --depth 50 --no-recurse-submodules <url> paper-forensics/<id>/repo
   git -C paper-forensics/<id>/repo rev-parse HEAD
   ```

   If `git` is unavailable, use `gh repo clone`, the forge's archive download
   (`/archive/<ref>.zip`), or read files through the forge's web UI/API. In an
   environment with web fetch but no shell, fetch the README, the file tree, and
   the files the conformance matrix needs.
3. Record the URL, the commit SHA, and the clone date in `STATE.md`. Every code
   citation from now on is `path:line@<short-sha>`.
4. Pick the commit that matches the paper. If the repo has tags or releases
   ("v1.0", "neurips-camera-ready"), or the README names a commit, audit that one
   and note it. Otherwise audit HEAD and also look at the latest commit before the
   paper's publication date (`git log --before=<date> -1`). A shallow clone may not reach that far back: run `git fetch --shallow-since=<date - 30 days>` or `git fetch --unshallow` first. Code changed after
   publication is not evidence about the published results. Note large diffs
   between the two.
5. Note the license. Do not redistribute the code in the report beyond short
   excerpts needed as evidence.

## Inventory

Write a short map in `audit/code.md`:

- Language(s), framework and versions (`requirements.txt`, `environment.yml`,
  `pyproject.toml`, `package.json`, `Cargo.toml`, `CMakeLists.txt`, ...).
  Unpinned dependencies are a reproducibility `minor`.
- Directory layout: model, data, training, evaluation, configs, scripts,
  notebooks, results.
- Configs: every config file, and which one each paper experiment corresponds to.
  A paper with five experiments and one config is a `note`. Ask: where did the
  others come from?
- Data: download scripts, preprocessing code, and any data files committed to the
  repo (check sizes; look for test labels committed alongside train data).
- Checkpoints and result files committed to the repo (`*.pt`, `*.ckpt`,
  `results/*.csv`, `*.json` logs).
- What is **missing** compared with the paper: experiments, baselines, ablations,
  or datasets with no code.

## Locate the entry points

Find, for each central claim, the command that is supposed to produce it (README,
scripts, Makefile, notebooks). Trace it statically: entry script → config loading →
model construction → data pipeline → training loop → evaluation → where the number
is printed or saved. This trace is the backbone of the conformance matrix.

## The conformance matrix

For every item in `method-spec.md` (A-*, L-*, H-*, P-*, D-*, E-*, S-*), find where
the code implements it and compare. Write `audit/conformance.md`:

```markdown
| spec id | paper says (source) | code does (path:line@sha) | status | severity | note |
|---|---|---|---|---|---|
| H-2 | label smoothing ε = 0.1 (eq 1, S2) | `eps: 0.2` configs/ls.yaml:7 | differs | major | high-leverage |
| E-2 | checkpoint: unspecified | picks max test acc, train.py:88 | resolves AS-2 → test-set selection | critical | see R1 |
| A-1 | ResNet-56 (S3) | resnet20 imported, models/__init__.py:12 | differs | critical | wrong model |
| L-1 | eq 1 | `F.cross_entropy(..., label_smoothing=cfg.eps)` losses.py:14 | matches | — | |
| P-4 | cosine schedule, 200 epochs | `epochs=100` train.py:21 | differs | major | |
| — | not in paper | mixup α=0.2 in data.py:40 | extra | major | unreported trick |
```

Statuses:

- **matches**: same behavior. Check the behavior, not the name. A function named
  `label_smoothing_loss` that does not smooth does not match.
- **differs**: implemented differently. Give both values.
- **missing**: in the paper, not in the code.
- **extra**: in the code, not in the paper: unreported tricks (extra
  augmentation, EMA, test-time augmentation, ensembling, warmup, gradient
  clipping, pretrained weights, extra data). Extras that plausibly change the
  central numbers are `major`.
- **resolves**: the code answers an `unspecified` item; close the assumption with
  the `file:line`.

How to judge severity: would a central number plausibly change if the code
followed the paper? High-leverage hyperparameters, the model, the loss, data
splits, and evaluation are where severity is usually `major` or `critical`;
logging, plotting, and refactors are not.

Check the defaults too. A value set in a config file may be overridden by a
command-line default, an environment variable, or a hard-coded value further
down. Follow the actual value that reaches the computation.

## Leakage and evaluation-integrity hunt

Search the code specifically for the design red flags (R1–R6 in
`ml-red-flags.md`). Useful searches (adapt to the language):

- Test data inside training or selection: `test` loaders used in the training
  loop, `best_acc` computed on test, early stopping on test, LR schedulers
  stepping on test metrics, `train_test_split` without a fixed seed or after
  fitting preprocessors.
- Preprocessing fitted on all data: `fit`/`fit_transform` (scalers, PCA,
  tokenizers, vocabularies) called before the split, or on the concatenation of
  splits.
- Split construction: shuffling before a temporal split; splitting by sample
  when the unit is patient/user/document; random seeds that change the split per
  run.
- Metric code: hand-written metrics that differ from the standard definition
  (macro vs micro, averaging over batches instead of samples, dropping the last
  incomplete batch, ignoring a class, computing on the training set).
- Evaluation filters: silently skipping failed examples, timeouts, or parse
  errors (common in LLM evaluations), which inflates accuracy.
- Seeds: seeding that makes "different seeds" identical, or reporting the max
  over seeds where the paper says mean.

Each hit is evidence with `path:line`. Read enough surrounding code to be sure
the path is actually used in the experiment that produced the claim, not dead
code or a debugging branch.

## Hard-coded and pre-computed results

- Numbers from the paper's tables appearing as literals in code, configs,
  notebooks, or plotting scripts. Search for the distinctive reported values
  (e.g. `93.8`, `0.9381`). A plotting script that reads a CSV of final numbers is
  normal; a script that *prints* the paper's numbers without computing them, or
  `if dataset == "X": acc = 93.8`, is `critical`.
- Result files (CSV/JSON/logs) committed to the repo. Compare them with the
  paper's tables: do they contain the per-seed runs the paper averages? Do their
  timestamps, hyperparameters, and commit hashes (if logged) match the described
  setup?
- Logs that show a different configuration from the paper (a logged `lr` or
  `epochs` that differs) are strong evidence. Cite the log line.
- Notebooks: outputs stored in `.ipynb` cells are evidence of what was actually
  run. Check that cell outputs match the paper and that cells were run in order
  (`execution_count` sequence).

## Can the tables be regenerated?

For each central table or figure, classify:

- **regenerable**: a documented command exists, the code path is complete, the
  data is obtainable, and the config matches the paper;
- **regenerable with changes**: possible after fixing listed differences (give
  them);
- **not regenerable**: code, configs, data, or checkpoints are missing; list what
  is missing;
- **contradicted**: the code, run as documented, would produce a different setup
  from the one the paper describes (cite the conformance rows).

## Repository history

Only what bears on the claims:

- Commits that change evaluation, splits, or reported numbers after the
  submission or publication date.
- History rewritten (force-push evidence such as a single squashed commit dated
  after publication) is a `note` only. It is common and benign.
- Issues or discussions where other users report failing to reproduce, with
  author responses. Summarize; cite issue numbers. Read them, do not post to them.

## Optional execution (gated)

Only after the user approves, and in an isolated environment (a fresh virtual
environment or container; never the user's global environment):

1. Install pinned dependencies. Record the resolved versions.
2. Run the smallest smoke configuration (a tiny subset, one epoch, CPU if
   possible) to confirm the path runs end to end.
3. Insert read-only probes where that is the cheapest way to settle a question
   (print the actual config reaching the model; assert the test set is not seen
   during training). Keep probes in a patch file in `runs/`, never in the
   authors' history.
4. Run full or reduced experiments per `reproduction-runs.md`.

## Reporting

- `audit/code.md`: fetch details (URL, SHA, date, license), inventory, entry
  points, leakage hunt results, hard-coded results search, regenerability per
  central table, history notes, and open questions for the authors.
- `audit/conformance.md`: the matrix.
- Flags with phase `code` in `flags.jsonl`, each citing `path:line@sha`.

Keep the tone factual: "`train.py:88` selects the checkpoint with the highest
test accuracy; the paper (S4) reports test accuracy of the selected checkpoint;
no validation split exists in `data.py`." That is enough. Do not characterize
motives.
