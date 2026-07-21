"""CIFAR-10 data with the stated augmentation (random crop + horizontal flip).

TRACE: data.get_loaders  <-  paper.md, Method (CIFAR-10; RandomCrop + HFlip).
  Normalisation stats are the standard CIFAR-10 values (assumed A-8; paper silent).
"""
from __future__ import annotations
import torch
from torchvision import datasets, transforms

_MEAN = (0.4914, 0.4822, 0.4465)   # A-8
_STD = (0.2470, 0.2435, 0.2616)    # A-8


def get_loaders(root="./data", batch_size=128, num_workers=2):
    train_tf = transforms.Compose([
        transforms.RandomCrop(32, padding=4),
        transforms.RandomHorizontalFlip(),
        transforms.ToTensor(),
        transforms.Normalize(_MEAN, _STD),
    ])
    test_tf = transforms.Compose([
        transforms.ToTensor(), transforms.Normalize(_MEAN, _STD)])
    train = datasets.CIFAR10(root, train=True, download=True, transform=train_tf)
    test = datasets.CIFAR10(root, train=False, download=True, transform=test_tf)
    return (
        torch.utils.data.DataLoader(train, batch_size, shuffle=True,
                                    num_workers=num_workers),
        torch.utils.data.DataLoader(test, batch_size, shuffle=False,
                                    num_workers=num_workers),
    )
