import argparse
import json
import os

import torch
import torch.nn.functional as F
import yaml
from torch.utils.data import DataLoader

from data import loaders
from models import resnet56


def evaluate(model, loader):
    model.eval()
    correct = total = 0
    with torch.no_grad():
        for x, y in loader:
            correct += (model(x).argmax(1) == y).sum().item()
            total += y.numel()
    return 100.0 * correct / total


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config")
    p.add_argument("--seed", type=int, default=0)
    args = p.parse_args()
    cfg = yaml.safe_load(open(args.config))
    torch.manual_seed(args.seed)

    train_set, test_set = loaders(cfg)
    train_dl = DataLoader(train_set, batch_size=cfg["batch_size"], shuffle=True)
    test_dl = DataLoader(test_set, batch_size=512)

    model = resnet56(num_classes=10)
    opt = torch.optim.SGD(model.parameters(), lr=cfg["lr"], momentum=cfg["momentum"],
                          weight_decay=cfg["weight_decay"])
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=cfg["epochs"])

    best_acc = 0.0
    for epoch in range(cfg["epochs"]):
        model.train()
        for x, y in train_dl:
            loss = F.cross_entropy(model(x), y, label_smoothing=cfg["label_smoothing"])
            opt.zero_grad()
            loss.backward()
            opt.step()
        sched.step()
        acc = evaluate(model, test_dl)
        if acc > best_acc:
            best_acc = acc
            torch.save(model.state_dict(), "best.pt")

    name = os.path.splitext(os.path.basename(args.config))[0]
    os.makedirs("runs", exist_ok=True)
    with open(f"runs/{name}_s{args.seed}.json", "w") as f:
        json.dump({"config": name, "seed": args.seed, "top1": best_acc}, f)


if __name__ == "__main__":
    main()
