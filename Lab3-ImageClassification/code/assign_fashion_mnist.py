import torch
import torch.nn as nn
import torch.optim as optim

import torchvision
import torchvision.transforms as transforms

from torch.utils.data import DataLoader
from assign_dataset import load_fashion_mnist

from torchvision import models

if __name__ == '__main__':

    if torch.cuda.is_available():
        device = torch.device(0)
    else:
        device = torch.device('cpu')
    print('Using device:', device)

    print('Loading Fashion-MNIST dataset...')
    trainset, testset = load_fashion_mnist()
    trainloader = DataLoader(trainset, batch_size=32, shuffle=True, num_workers=2)
    testloader = DataLoader(testset, batch_size=32, shuffle=False, num_workers=2)


    ## your code here
    # TODO: load ResNet18 from PyTorch Hub, and train it to achieve 90+% classification accuracy on Fashion-MNIST.
    # model = torch.hub.load('pytorch/vision:v0.10.0','resnet18',pretrained=True)
    model = models.resnet18(weights='IMAGENET1K_V1')

    # 修改第一层卷积：输入通道 3 -> 1
    model.conv1 = nn.Conv2d(1, 64, kernel_size=(7, 7), stride=(2, 2), padding=(3, 3), bias=False)
    # 修改全连接层：输出类别 1000 -> 10
    model.fc = nn.Linear(in_features=512, out_features=10, bias=True)
    model = model.to(device)
    # 数据增强
    train_preprocess = nn.Sequential(
        transforms.Resize((224,224)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(10),
    ).to(device)
    test_preprocess = nn.Sequential(
        transforms.Resize((224,224)),
    ).to(device)

    optimizer = optim.Adam(model.parameters(), lr=0.0001)
    loss_fn = nn.CrossEntropyLoss()
    num_epochs = 5
    print(f"Start Training for {num_epochs} epochs...")

    model.train()
    for epoch in range(num_epochs):
        running_loss = 0.0

        for i, batch in enumerate(trainloader, 0):
            images, labels = batch

            # resize to fit the input size of resnet18
            images = images.to(device)
            labels = labels.to(device)

            images = train_preprocess(images)
            
            # feed into model
            optimizer.zero_grad()
            outputs = model(images)

            # compute loss, back propagation, etc.
            loss = loss_fn(outputs, labels)
            loss.backward()
            optimizer.step()

            running_loss += loss.item()

            if i % 100 == 99:
                print(f'[Epoch {epoch + 1}, Batch {i + 1}] Loss: {running_loss / 100:.3f}')
                running_loss = 0.0


    torch.save(model.state_dict(), 'fashion_mnist.pth')
    print("Model saved to fashion_mnist.pth")


    ## test
    @torch.no_grad()
    def accuracy(model, data_loader):
        model.eval()
        correct, total = 0, 0
        for batch in data_loader:
            images, labels = batch
            images = images.to(device)
            labels = labels.to(device)

            images = test_preprocess(images)

            outputs = model(images)
            _, predicted = torch.max(outputs.data, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()
        return correct / total

    train_acc = accuracy(model, trainloader)
    test_acc = accuracy(model, testloader)

    print('Accuracy on the train set: %f %%' % (100 * train_acc))
    print('Accuracy on the test set: %f %%' % (100 * test_acc))
