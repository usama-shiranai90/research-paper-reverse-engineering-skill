# Paper Forensics report: A Tiny Reproducible Result on CIFAR-10

> Expected output of the skill on this toy example (standard depth). Use it to
> check the skill end to end: a run should find at least flags F-01 to F-05 and
> reach rating D or C. Everything here is fictional.

**Paper:** A Tiny Reproducible Result on CIFAR-10 (toy example, `paper.md`)
**Code:** `examples/toy-paper/repo/` (local, no commit SHA; cited as `path:line`)
**Depth:** standard. Paper and code audited statically; no code executed.

## Summary

**Rating: D — Central claims not supported**

The paper claims that changing only the loss (label smoothing, ε = 0.1) improves
ResNet-56 on CIFAR-10 from 93.0% to 93.8%. The reported numbers are internally
consistent. The released code, however, differs from the paper in ways that bear
directly on that comparison: the method arm uses ε = 0.2 and an extra
augmentation the baseline does not get, and both arms report the best test-set
accuracy over epochs. As released, the code cannot isolate the effect the paper
attributes to label smoothing.

**Most consequential findings**
1. **F-01 (critical, methodology):** the checkpoint is selected on the test set:
   `train.py:50-52` keeps the maximum test accuracy across epochs, and
   `train.py:58` reports it. There is no validation split.
2. **F-02 (major):** the method arm adds `RandomErasing(p=0.5)`
   (`configs/ls.yaml:9`, `data.py:7-8`) that the baseline does not get; the paper
   (S2) says "the only change from baseline is the loss".
3. **F-03 (major):** ε = 0.2 in code (`configs/ls.yaml:8`) vs ε = 0.1 in the paper
   (Abstract, S2, eq 1).

**What would change this rating:** the code and configs that produced Table 1,
or a rerun with ε = 0.1, identical augmentation for both arms, 200 epochs, and
the final-epoch (or validation-selected) checkpoint.

## Claims

| Claim | Tier | Reported | Verdict | Confidence | Key evidence |
|---|---|---|---|---|---|
| C-01 baseline reaches 93.0% | central | 93.0 (T1 r1, mean of 3) | PARTIALLY SUPPORTED | medium | numbers consistent; F-01, F-04 |
| C-02 label smoothing reaches 93.8% | central | 93.8 (T1 r2, mean of 3) | PARTIALLY SUPPORTED | medium | numbers consistent; F-01, F-03, F-04 |
| C-03 gain of +0.8 pt is due to label smoothing | central | +0.8 pt (Abstract, T1) | NOT SUPPORTED (as attributed) | medium | F-02, F-03 |

## The method, reverse-engineered

ResNet-56 (A-1), SGD momentum 0.9 (H-1, H-2), cosine schedule over 200 epochs
(H-3, H-4), batch 128 (H-5), crop + flip augmentation (D-2), label-smoothed
cross-entropy (L-1, eq 1, ε = 0.1). Evaluation: top-1 on the CIFAR-10 test set,
mean of 3 seeds (E-1). Unspecified: learning rate, weight decay, weight init,
seed values, checkpoint selection rule (E-2, high leverage).

## Findings by area

### Mathematics
eq 1 checked: the smoothed target sums to 1 for any ε in [0,1]; ε = 0 recovers
cross-entropy. Verified.

### Statistics and reported numbers
Per-seed means recompute exactly: (92.9 + 93.1 + 93.0)/3 = 93.0 and
(93.7 + 93.9 + 93.8)/3 = 93.8. Delta 93.8 − 93.0 = 0.8 matches the abstract.
Seed SD is 0.1 in both arms, so the gain is well outside seed variance. No
significance test is reported (note only; the margin is 8 SDs).

### Figures and tables
Fig 1 (SVG, read from coordinates): the curve labels state 93.0 and 93.8,
matching Table 1. The curves are still rising at the right edge (note F-06).

### Experimental design
R1 (test-set selection) not determinable from the paper; resolved by code as a
concern (F-01). R7/R8 (unequal treatment of arms) concern (F-02).

### Code vs paper

| spec id | paper says | code does | status | severity |
|---|---|---|---|---|
| A-1 | ResNet-56 (S2) | `from models import resnet56` (`train.py:11`); `models` is not in the repo | missing | major (F-05) |
| L-1 | eq 1, ε = 0.1 | `label_smoothing=cfg[...]` (`train.py:45`), ε = 0.2 (`configs/ls.yaml:8`) | differs | major (F-03) |
| H-4 | 200 epochs (S2) | `epochs: 100` (`configs/*.yaml:2`) | differs | major (F-04) |
| D-2 | crop + flip, both arms | adds RandomErasing for method only (`data.py:7-8`, `configs/ls.yaml:9`) | extra | major (F-02) |
| E-1 | mean over 3 seeds | mean over run files (`eval.py:12`) | matches | — |
| E-2 | unspecified | best test accuracy over epochs (`train.py:50-52`) | resolves AS: test-set selection | critical (F-01) |

Dependencies are unpinned (`requirements.txt`). Table 1 is **not regenerable**
(the `models` module is missing) and, if it were, the configs would run a
different setup from the one the paper describes (**contradicted**).

## All flags

| ID | Severity | Type | Title | Location | Claims | Benign explanations | Resolution |
|---|---|---|---|---|---|---|---|
| F-01 | critical | methodology | Checkpoint selected on test set | `train.py:50-52,58` | C-01..C-03 | Released code differs from the code used for the paper | Report final-epoch or validation-selected results |
| F-02 | major | methodology | Extra augmentation in the method arm only | `data.py:7-8`, `configs/ls.yaml:9` | C-03 | Leftover from a later experiment | Rerun with identical augmentation |
| F-03 | major | methodology | ε = 0.2 in code vs 0.1 in paper | `configs/ls.yaml:8`; eq 1 | C-02, C-03 | Config edited after the paper | Confirm ε used for Table 1 |
| F-04 | major | reproducibility | 100 epochs in code vs 200 in paper | `configs/*.yaml:2`; S2 | C-01, C-02 | Shortened config for quick runs | Confirm epochs |
| F-05 | major | reproducibility | `models` module missing | `train.py:11` | all | Forgotten file | Release `models/` |
| F-06 | note | reporting | Curves still rising at last epoch | Fig 1 | C-01, C-02 | Plot truncated | Show full training |

## Questions for the authors

1. Which split was used to choose the checkpoint reported in Table 1?
2. Which ε and which augmentation were used for each row of Table 1?
3. How many epochs were Table 1's models trained for?
4. Could you release the `models` module?

## Limitations of this audit

No code was run. The released code may differ from the code that produced the
paper's numbers; findings F-01 to F-04 describe the released code.
