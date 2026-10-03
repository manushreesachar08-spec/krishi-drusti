"""Offline model training script for the PlantVillage disease classifier.

Usage (run from project root):
    python -m src.services.model_trainer --data_dir data/plantvillage --epochs 10

This script is NEVER called by the Streamlit app at runtime.
It downloads / uses the PlantVillage dataset, fine-tunes a ResNet-18, and
saves the trained model to models/plant_disease_model.pth.
"""

import argparse
import os
import sys

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from torchvision import datasets, models, transforms


def get_data_transforms():
    """Return train and validation transforms with ImageNet normalization."""
    return {
        "train": transforms.Compose([
            transforms.RandomResizedCrop(224),
            transforms.RandomHorizontalFlip(),
            transforms.RandomRotation(15),
            transforms.ColorJitter(brightness=0.2, contrast=0.2),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
        ]),
        "val": transforms.Compose([
            transforms.Resize(256),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
        ]),
    }


def build_model(num_classes: int = 38) -> nn.Module:
    """Create a ResNet-18 with a new classification head for PlantVillage."""
    model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
    num_ftrs = model.fc.in_features
    model.fc = nn.Linear(num_ftrs, num_classes)
    return model


def train_model(
    data_dir: str,
    save_path: str = "models/plant_disease_model.pth",
    epochs: int = 10,
    batch_size: int = 32,
    learning_rate: float = 0.001,
) -> None:
    """Fine-tune ResNet-18 on PlantVillage and save the model.

    Parameters
    ----------
    data_dir : str
        Root directory containing train/ and optionally val/ subdirectories.
        Each subdirectory should have one folder per class in the standard
        PlantVillage naming convention (e.g. ``Tomato___Early_blight/``).
    save_path : str
        Where to save the trained model.
    epochs : int
        Number of training epochs.
    batch_size : int
        Batch size for data loaders.
    learning_rate : float
        Initial learning rate for SGD.
    """
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")

    data_transforms = get_data_transforms()

    # Support both split (train/val) and single-folder layouts.
    train_dir = os.path.join(data_dir, "train")
    val_dir = os.path.join(data_dir, "val")
    if not os.path.isdir(train_dir):
        # Single-folder layout — use the data_dir directly for training.
        train_dir = data_dir
        val_dir = None

    train_dataset = datasets.ImageFolder(train_dir, data_transforms["train"])
    num_classes = len(train_dataset.classes)
    print(f"Found {len(train_dataset)} training images in {num_classes} classes.")
    print(f"Classes: {train_dataset.classes[:5]}... (showing first 5)")

    train_loader = DataLoader(
        train_dataset, batch_size=batch_size, shuffle=True, num_workers=2
    )

    val_loader = None
    if val_dir and os.path.isdir(val_dir):
        val_dataset = datasets.ImageFolder(val_dir, data_transforms["val"])
        val_loader = DataLoader(
            val_dataset, batch_size=batch_size, shuffle=False, num_workers=2
        )
        print(f"Found {len(val_dataset)} validation images.")

    model = build_model(num_classes=num_classes).to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.SGD(model.parameters(), lr=learning_rate, momentum=0.9)
    scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=7, gamma=0.1)

    best_acc = 0.0

    for epoch in range(epochs):
        print(f"\nEpoch {epoch + 1}/{epochs}")
        print("-" * 30)

        # --- Training phase ---
        model.train()
        running_loss = 0.0
        running_corrects = 0
        total = 0

        for inputs, labels in train_loader:
            inputs, labels = inputs.to(device), labels.to(device)
            optimizer.zero_grad()
            outputs = model(inputs)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()

            _, preds = torch.max(outputs, 1)
            running_loss += loss.item() * inputs.size(0)
            running_corrects += torch.sum(preds == labels).item()
            total += inputs.size(0)

        scheduler.step()
        epoch_loss = running_loss / total
        epoch_acc = running_corrects / total
        print(f"Train Loss: {epoch_loss:.4f}  Acc: {epoch_acc:.4f}")

        # --- Validation phase ---
        if val_loader:
            model.eval()
            val_loss = 0.0
            val_corrects = 0
            val_total = 0
            with torch.no_grad():
                for inputs, labels in val_loader:
                    inputs, labels = inputs.to(device), labels.to(device)
                    outputs = model(inputs)
                    loss = criterion(outputs, labels)
                    _, preds = torch.max(outputs, 1)
                    val_loss += loss.item() * inputs.size(0)
                    val_corrects += torch.sum(preds == labels).item()
                    val_total += inputs.size(0)

            val_epoch_loss = val_loss / val_total
            val_epoch_acc = val_corrects / val_total
            print(f"Val   Loss: {val_epoch_loss:.4f}  Acc: {val_epoch_acc:.4f}")

            if val_epoch_acc > best_acc:
                best_acc = val_epoch_acc

    # --- Save the model ---
    os.makedirs(os.path.dirname(save_path) or ".", exist_ok=True)
    torch.save(model, save_path)
    print(f"\nModel saved to {save_path}")
    print(f"Best validation accuracy: {best_acc:.4f}" if val_loader else "No validation set.")


def main():
    parser = argparse.ArgumentParser(
        description="Train a ResNet-18 on PlantVillage for crop disease classification."
    )
    parser.add_argument(
        "--data_dir",
        type=str,
        default="data/plantvillage",
        help="Root of the PlantVillage dataset (containing class folders or train/val splits).",
    )
    parser.add_argument(
        "--save_path",
        type=str,
        default="models/plant_disease_model.pth",
        help="Output path for the trained model.",
    )
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--batch_size", type=int, default=32)
    parser.add_argument("--lr", type=float, default=0.001)
    args = parser.parse_args()

    if not os.path.isdir(args.data_dir):
        print(f"ERROR: Data directory '{args.data_dir}' does not exist.")
        print("Download the PlantVillage dataset first. See docs/DATA_AND_MODEL.md.")
        sys.exit(1)

    train_model(
        data_dir=args.data_dir,
        save_path=args.save_path,
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.lr,
    )


if __name__ == "__main__":
    main()
