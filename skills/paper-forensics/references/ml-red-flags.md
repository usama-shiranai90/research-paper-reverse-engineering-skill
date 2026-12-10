# Phase 5b: Experimental-design red flags (ML and empirical CS)

A checklist of design problems that inflate results without any fabrication. Most
are honest mistakes. All of them matter for whether a claim is supported. Check
each against the paper (and later, in phase 6, against the code, which often
settles it).

For each item record: `ok | concern | not determinable from the paper`, the
evidence, and a flag if it is a concern. "Not determinable" items become
questions for the code audit or for the authors.

## Evaluation integrity

| # | Check | Typical severity if present |
|---|---|---|
| R1 | **Test-set model selection**: hyperparameters, early stopping, or checkpoint chosen on the test set; no separate validation split described | major; critical if the margin is small |
| R2 | **Train/test leakage**: overlap between splits, near-duplicates, the same subject/patient/user in both, temporal leakage (training on the future), features computed on the full dataset before splitting (normalization, PCA, vocabulary, target encoding) | critical when it explains the central gain |
| R3 | **Benchmark contamination**: pretrained models (especially LLMs) evaluated on benchmarks likely in their pretraining data, with no contamination analysis | major for LLM evaluation claims |
| R4 | **Metric mismatch**: the reported metric differs from the standard one for the benchmark (macro vs micro F1, different BLEU tokenization, top-5 called accuracy, a non-standard IoU threshold) | major if the comparison is to numbers computed the standard way |
| R5 | **Split mismatch**: comparing test numbers with baselines' validation numbers, or using a different version of the dataset | major |
| R6 | **Evaluation on a subset** of the benchmark without saying so, or with the subset chosen after seeing results | major |

## Comparison fairness

| # | Check | Severity |
|---|---|---|
| R7 | **Unequal tuning**: method tuned extensively; baselines at default settings or copied from older papers | major |
| R8 | **Unequal budgets**: more parameters, data, compute, pretraining, or epochs for the method than for the baselines, not disclosed or not controlled | major |
| R9 | **Missing strong baselines**: the obvious current state of the art for the stated task is absent | minor to major |
| R10 | **Weakened baselines**: baseline numbers lower than in the baseline's own paper under the claimed-same setup, without explanation | major |
| R11 | **Best-of-N vs single/mean** across rows | major if central |

## Statistical design

| # | Check | Severity |
|---|---|---|
| R12 | Number of seeds or runs not stated; no variance on margins within typical noise | major if central |
| R13 | Many configurations, datasets, or metrics tried; only favorable ones reported (look for "we report the best", odd dataset choices, appendix results contradicting the main text) | major |
| R14 | Ablations that do not isolate the claimed component (change two things at once) | minor to major |
| R15 | Claims of generality ("works across domains") supported by one or two datasets | minor |

## Reporting completeness

| # | Check | Severity |
|---|---|---|
| R16 | Hyperparameters for the method or the baselines missing (count high-leverage `unspecified` items in the spec) | minor to major |
| R17 | Compute, hardware, and run time missing where efficiency is claimed | major for efficiency claims |
| R18 | Data preprocessing or filtering described vaguely ("we clean the data") when it could change results | minor to major |
| R19 | Code or data promised ("will be released") but missing after publication; links dead | note to minor (not an integrity flag by itself) |
| R20 | Reproducibility checklist answers contradicted by the paper (checklist says seeds reported; they are not) | minor |

## Domain packs

Add field-specific checks when the paper is in these areas:

- **LLMs / NLP**: prompt selection on the test set; few-shot examples drawn from the
  test set; evaluation by an LLM judge from the same family as the model; output
  parsing that silently drops failures; temperature and sampling unspecified.
- **Reinforcement learning**: number of seeds (fewer than 5 is weak); reporting
  max over training instead of final performance; different environment versions;
  evaluation episodes counted from training.
- **Vision**: test-time augmentation for the method only; resolution differences
  between method and baselines; ImageNet validation set used for tuning and
  reporting.
- **Medical / clinical ML**: patient-level vs image-level splits; site leakage;
  label leakage through metadata; AUROC reported without prevalence or calibration.
- **Time series / finance**: lookahead bias; random (not temporal) splits;
  survivorship bias in the universe of assets.
- **Systems / performance**: warm vs cold caches; different hardware for the
  baselines; cherry-picked workloads; no variance across runs.

## Reporting

`audit/design.md`: the checklist table with status and evidence per row, then the
flags raised (phase `design`) in `flags.jsonl`. Hand every "not determinable"
item to phase 6 as a specific question to answer from the code.
