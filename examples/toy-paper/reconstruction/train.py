"""Training loop for the toy paper reconstruction. Reads everything from config.yaml.

TRACE: train.main  <-  paper.md, Method (SGD+momentum, cosine over 200 epochs,
  batch 128, label smoothing eps=0.1). No magic constants: all values come from config.
Run a cheap smoke test with:  python train.py --smoke
"""
from __future__ import annotations
import argparse, random
import numpy as np
import torch
import yaml

from model import resnet56
from losses import label_smoothing_ce
from data import get_loaders
from eval import top1


def _v(node):  # unwrap {value,source,status} -> value
    return node["value"] if isinstance(node, dict) and "value" in node else node


def set_seed(seed: int):
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.yaml")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--smoke", action="store_true",
                    help="1 epoch, tiny subset — exercises the pipeline for ~free")
    args = ap.parse_args()

    cfg = yaml.safe_load(open(args.config))
    device = "cuda" if torch.cuda.is_available() else "cpu"
    epochs = 1 if args.smoke else _v(cfg["schedule"]["epochs"])
    bs = _v(cfg["train"]["batch_size"])
    eps = _v(cfg["loss"]["epsilon"])

    set_seed(args.seed)
    model = resnet56(_v(cfg["model"]["num_classes"])).to(device)
    opt = torch.optim.SGD(model.parameters(), lr=_v(cfg["optim"]["lr"]),
                          momentum=_v(cfg["optim"]["momentum"]),
                          weight_decay=_v(cfg["optim"]["weight_decay"]))
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=epochs)
    train_loader, test_loader = get_loaders(batch_size=bs)

    for epoch in range(epochs):
        model.train()
        for i, (x, y) in enumerate(train_loader):
            x, y = x.to(device), y.to(device)
            opt.zero_grad()
            loss = label_smoothing_ce(model(x), y, epsilon=eps)
            loss.backward(); opt.step()
            if args.smoke and i >= 20:
                break
        sched.step()
    acc = top1(model, test_loader, device)
    print(f"seed={args.seed} top1={acc:.2f}")


if __name__ == "__main__":
    main()
