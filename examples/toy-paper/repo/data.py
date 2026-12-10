import torchvision.transforms as T
from torchvision.datasets import CIFAR10


def loaders(cfg, root="data"):
    aug = [T.RandomCrop(32, padding=4), T.RandomHorizontalFlip(), T.ToTensor()]
    if cfg.get("random_erasing"):
        aug.append(T.RandomErasing(p=0.5))
    train = CIFAR10(root, train=True, download=True, transform=T.Compose(aug))
    test = CIFAR10(root, train=False, download=True, transform=T.ToTensor())
    return train, test
