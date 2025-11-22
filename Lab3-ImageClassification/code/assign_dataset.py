import matplotlib.pyplot as plt
import numpy as np

import torch
from torchvision.datasets import CIFAR10, MNIST, FashionMNIST
from torchvision.transforms import ToTensor
from torchvision import transforms

def load_mnist():
    transform = transforms.Compose([
        # Resize to 28x28, convert to grayscale, to tensor and normalize
        transforms.ToTensor(),
        transforms.Normalize((0.5,), (0.5,)),
    ])

    trainset = MNIST(root='./data', train=True,
                       download=True, transform=transform)
    testset = MNIST(root='./data', train=False,
                      download=True, transform=transform)
    return trainset, testset


def load_cifar10():
    transform = transforms.Compose([
        # convert to grayscale, to tensor and normalize
        transforms.Resize((28,28)),
        transforms.Grayscale(num_output_channels=1),
        transforms.ToTensor(),
        transforms.Normalize((0.5,), (0.5,)),
    ])

    trainset = CIFAR10(root='./data', train=True,
                       download=True, transform=transform)
    testset = CIFAR10(root='./data', train=False,
                      download=True, transform=transform)
    return trainset, testset


def load_fashion_mnist():
    transform = transforms.Compose([
        # convert to tensor and normalize
        transforms.ToTensor(),
        transforms.Normalize((0.5,), (0.5,)),
    ])

    trainset = FashionMNIST(root='./data', train=True,
                       download=True, transform=transform)
    testset = FashionMNIST(root='./data', train=False,
                      download=True, transform=transform)
    return trainset, testset


# functions to show an image
def imshow(img):
    img = img / 2 + 0.5     # unnormalize
    npimg = img.numpy()
    plt.imshow(np.transpose(npimg, (1, 2, 0)), cmap='gray' if npimg.shape[0]==1 else None)
    plt.show()
