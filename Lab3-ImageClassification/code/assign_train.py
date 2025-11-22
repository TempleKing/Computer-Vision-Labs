import os
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

import torch
import torch.nn as nn
import torch.optim as optim
import torchvision
from torchvision import transforms

from torch.utils.data import DataLoader
from assign_dataset import load_mnist, load_cifar10, load_fashion_mnist, imshow
from assign_model import LeNet5

if __name__ == '__main__':

    if torch.cuda.is_available():
        device = torch.device('cuda:0')
    else:
        device = torch.device('cpu')
    print('Using device:', device)

    trainset, testset = load_mnist()
    trainloader = DataLoader(trainset, batch_size=32, shuffle=True, num_workers=2)
    testloader = DataLoader(testset, batch_size=32, shuffle=False, num_workers=2)


    model = LeNet5.to(device)

    # define loss function and optimizer
    loss_fn = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    #在第 2 轮和第 4 轮调整学习率
    scheduler = optim.lr_scheduler.MultiStepLR(optimizer,milestones=[2,4], gamma=0.2)


    # loop over the dataset multiple times
    num_epoch = 5
    model.train()

    # test
    @torch.no_grad()
    def get_accuracy(model, data_loader):
        model.eval()
        correct, total = 0, 0
        for batch in data_loader:
            images, labels = batch
            images = images.to(device)
            labels = labels.to(device)

            outputs = model(images)
            _, predicted = torch.max(outputs.data, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()
        return correct / total


    for epoch in range(num_epoch):
        running_loss = 0.0
        for i, batch in enumerate(trainloader, 0):
            # get the images; batch is a list of [images, labels]
            images, labels = batch
            images = images.to(device)
            labels = labels.to(device)

            optimizer.zero_grad()  # zero the parameter gradients

            # get prediction
            outputs = model(images)
            # compute loss
            loss = loss_fn(outputs, labels)
            # reduce loss
            loss.backward()
            optimizer.step()


            # print statistics
            running_loss += loss.item()
            if i % 1000 == 999:  # print every 1000 mini-batches
                current_lr = optimizer.param_groups[0]['lr']
                train_acc = get_accuracy(model, trainloader)
                test_acc = get_accuracy(model, testloader)

                print('[epoch %2d, batch %5d] loss: %.3f | lr: %.6f' %
                    (epoch + 1, i + 1, running_loss / 1000, current_lr))
                running_loss = 0.0

                print('Accuracy on the train set: %.2f %%' % (100 * train_acc))
                print('Accuracy on the test set: %.2f %%' % (100 * test_acc))
                # print('The current learning rate is: %f ' % (scheduler.get_last_lr()[0]))
        scheduler.step()


    model_file = 'model.pth'
    torch.save(model.state_dict(), model_file)
    print(f'Model saved to {model_file}.')

    print('Finished Training')


    # show some prediction result
    dataiter = iter(testloader)
    # images, labels = dataiter.next()
    images, labels = next(dataiter)
    images = images.to(device)
    predictions = model(images).argmax(1).detach().cpu()

    classes = trainset.classes
    print('GroundTruth: ', ' '.join('%5s' % classes[i] for i in labels))
    print('Prediction: ', ' '.join('%5s' % classes[i] for i in predictions))
    imshow(torchvision.utils.make_grid(images.cpu()))

    # final accuracy
    @torch.no_grad()
    def accuracy(model, data_loader):
        model.eval()
        correct, total = 0, 0
        for batch in data_loader:
            images, labels = batch
            images = images.to(device)
            labels = labels.to(device)

            outputs = model(images)
            _, predicted = torch.max(outputs.data, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()
        return correct / total

    # train_acc = accuracy(model, trainloader)
    test_acc = accuracy(model, testloader)

    # print('Accuracy on the train set: %f %%' % (100 * train_acc))
    print('Final Accuracy on the test set: %f %%' % (100 * test_acc))
    # print('Accuracy on the train set: %f %%' % (100 * train_acc))
    print('Accuracy on the test set: %f %%' % (100 * test_acc))
