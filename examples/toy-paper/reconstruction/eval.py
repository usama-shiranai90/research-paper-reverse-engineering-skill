"""Metric matching the tested claim: top-1 accuracy on the CIFAR-10 test split.

TRACE: eval.top1  <-  paper.md, Results / Table 1 (top-1 %). Paper reports the
  MEAN over 3 seeds; compare our per-seed runs' mean, not a single best run.
"""
from __future__ import annotations
import torch


@torch.no_grad()
def top1(model, loader, device="cpu") -> float:
    model.eval()
    correct = total = 0
    for x, y in loader:
        x, y = x.to(device), y.to(device)
        pred = model(x).argmax(1)
        correct += (pred == y).sum().item()
        total += y.numel()
    return 100.0 * correct / max(total, 1)
