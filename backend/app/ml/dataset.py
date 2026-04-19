from __future__ import annotations

from pathlib import Path

from torch.utils.data import DataLoader, random_split
from torchvision import datasets, transforms


def build_image_transforms(image_size: int) -> transforms.Compose:
    return transforms.Compose(
        [
            transforms.Resize((image_size, image_size)),
            transforms.Grayscale(num_output_channels=3),
            transforms.RandomHorizontalFlip(p=0.2),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ]
    )


def create_dataloaders(
    dataset_dir: Path,
    image_size: int,
    batch_size: int,
    val_split: float,
) -> tuple[DataLoader, DataLoader, list[str]]:
    transform = build_image_transforms(image_size)
    dataset = datasets.ImageFolder(root=str(dataset_dir), transform=transform)

    total = len(dataset)
    val_size = max(1, int(total * val_split))
    train_size = max(1, total - val_size)

    if train_size + val_size > total:
        val_size = total - train_size

    train_dataset, val_dataset = random_split(dataset, [train_size, val_size])

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, num_workers=0)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, num_workers=0)

    return train_loader, val_loader, dataset.classes
