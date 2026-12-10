# A Tiny Reproducible Result on CIFAR-10

## Abstract
We show that adding label smoothing (0.1) to a ResNet-56 baseline improves
top-1 accuracy on CIFAR-10 by **0.8 points**, from 93.0% to 93.8%.

## Method
We train ResNet-56 with SGD (momentum 0.9), a cosine learning-rate schedule over
200 epochs, batch size 128, and standard augmentation (random crop + horizontal
flip). The only change from baseline is the loss: cross-entropy with label
smoothing $\varepsilon = 0.1$,

$$ \mathcal{L} = -\sum_k \tilde{y}_k \log p_k,\quad \tilde{y}_k = (1-\varepsilon)y_k + \varepsilon/K . $$

## Results
Table 1 reports mean top-1 over 3 seeds. The learning curves are in Figure 1.

| Model                     | Top-1 (%) |
|---------------------------|-----------|
| ResNet-56 (baseline)      | 93.0      |
| ResNet-56 + label smooth  | 93.8      |

See `tables/table1_results.csv` for per-seed values.

![Figure 1: test accuracy vs epoch for both models.](figures/fig1_curve.svg)

## Code and data availability
Code to reproduce all results is released in the `repo/` directory next to this
paper. CIFAR-10 is publicly available.
