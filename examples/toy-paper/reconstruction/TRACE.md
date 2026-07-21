# TRACE — paper ↔ code map (toy-paper reconstruction)

| code unit                    | paper source (paper.md) | notes                                         |
|------------------------------|-------------------------|-----------------------------------------------|
| model.ResNet56 / resnet56    | Method                  | CIFAR ResNet, 6n+2, n=9 → 56 layers           |
| model.BasicBlock             | Method (implied)        | standard He et al. residual block (assumed A-9)|
| losses.label_smoothing_ce    | Method, displayed eq    | ε=0.1 from the equation                       |
| data.get_loaders             | Method                  | RandomCrop+HFlip stated; norm stats A-8        |
| train.main (SGD, cosine, 200)| Method                  | lr A-6, weight_decay A-7 (paper silent)        |
| eval.top1                    | Results / Table 1       | compare MEAN over 3 seeds (A-5), not best run  |

Every unit with a `status: assumed` value in config.yaml links a ledger id (A-N).
Nothing here is unexplained: each code unit is either sourced to the paper or flagged
as an assumption.
