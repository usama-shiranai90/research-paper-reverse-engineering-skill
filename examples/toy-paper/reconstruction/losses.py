"""Objective functions for the toy paper reconstruction.

TRACE: losses.label_smoothing_ce  <-  paper.md, Method, the displayed equation
  L = -sum_k y~_k log p_k,  y~_k = (1-eps) y_k + eps/K
"""
from __future__ import annotations
import torch
import torch.nn.functional as F


def label_smoothing_ce(logits: torch.Tensor, targets: torch.Tensor,
                        epsilon: float = 0.1) -> torch.Tensor:
    """Cross-entropy with label smoothing (paper eq in Method).

    logits:  (N, K) unnormalised scores
    targets: (N,) integer class labels in [0, K)
    epsilon: smoothing weight; paper uses 0.1
    """
    n, k = logits.shape
    log_p = F.log_softmax(logits, dim=-1)                 # log p_k
    # y~_k = (1-eps) * onehot + eps/K   ->   L = -sum_k y~_k log p_k
    nll = -log_p.gather(1, targets.unsqueeze(1)).squeeze(1)   # -log p_{true}
    smooth = -log_p.mean(dim=-1)                              # -mean_k log p_k
    loss = (1.0 - epsilon) * nll + epsilon * smooth
    return loss.mean()


if __name__ == "__main__":
    # Unit check: at epsilon=0 this must equal plain cross-entropy.
    torch.manual_seed(0)
    logits = torch.randn(8, 10)
    targets = torch.randint(0, 10, (8,))
    ours = label_smoothing_ce(logits, targets, epsilon=0.0)
    ref = F.cross_entropy(logits, targets)
    assert torch.allclose(ours, ref, atol=1e-6), (ours, ref)
    print("ok: eps=0 matches F.cross_entropy")
