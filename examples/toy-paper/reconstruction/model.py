"""ResNet-56 for CIFAR, faithful to the standard He et al. design.

TRACE: model.ResNet56  <-  paper.md, Method ("ResNet-56 ... on CIFAR-10")
  CIFAR ResNet: 6n+2 layers over 3 stages of n basic blocks; n=9 -> 56 layers,
  channel widths 16/32/64, stride-2 downsample at stage boundaries.
"""
from __future__ import annotations
import torch.nn as nn


class BasicBlock(nn.Module):
    def __init__(self, in_ch: int, out_ch: int, stride: int = 1):
        super().__init__()
        self.conv1 = nn.Conv2d(in_ch, out_ch, 3, stride, 1, bias=False)
        self.bn1 = nn.BatchNorm2d(out_ch)
        self.conv2 = nn.Conv2d(out_ch, out_ch, 3, 1, 1, bias=False)
        self.bn2 = nn.BatchNorm2d(out_ch)
        self.relu = nn.ReLU(inplace=True)
        self.shortcut = nn.Sequential()
        if stride != 1 or in_ch != out_ch:
            self.shortcut = nn.Sequential(
                nn.Conv2d(in_ch, out_ch, 1, stride, bias=False),
                nn.BatchNorm2d(out_ch),
            )

    def forward(self, x):
        out = self.relu(self.bn1(self.conv1(x)))
        out = self.bn2(self.conv2(out))
        out = out + self.shortcut(x)
        return self.relu(out)


class ResNetCIFAR(nn.Module):
    def __init__(self, n: int = 9, num_classes: int = 10):
        super().__init__()
        self.in_ch = 16
        self.stem = nn.Sequential(
            nn.Conv2d(3, 16, 3, 1, 1, bias=False), nn.BatchNorm2d(16),
            nn.ReLU(inplace=True))
        self.stage1 = self._stage(16, n, stride=1)
        self.stage2 = self._stage(32, n, stride=2)
        self.stage3 = self._stage(64, n, stride=2)
        self.pool = nn.AdaptiveAvgPool2d(1)
        self.fc = nn.Linear(64, num_classes)

    def _stage(self, out_ch: int, n: int, stride: int):
        layers, s = [], stride
        for _ in range(n):
            layers.append(BasicBlock(self.in_ch, out_ch, s))
            self.in_ch, s = out_ch, 1
        return nn.Sequential(*layers)

    def forward(self, x):
        x = self.stem(x)
        x = self.stage3(self.stage2(self.stage1(x)))
        x = self.pool(x).flatten(1)
        return self.fc(x)


def resnet56(num_classes: int = 10) -> ResNetCIFAR:
    return ResNetCIFAR(n=9, num_classes=num_classes)   # 6*9+2 = 56
