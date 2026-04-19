from __future__ import annotations

import json
from pathlib import Path

import torch
import torch.nn as nn
from app.ml.dataset import create_dataloaders
from app.ml.model import build_mobilenetv2_classifier, unfreeze_backbone
from torch.optim import Adam


def _evaluate(model: nn.Module, loader, device: torch.device) -> tuple[float, float]:
    model.eval()
    criterion = nn.CrossEntropyLoss()

    loss_total = 0.0
    total = 0
    correct = 0

    with torch.no_grad():
        for images, labels in loader:
            images = images.to(device)
            labels = labels.to(device)

            logits = model(images)
            loss = criterion(logits, labels)

            loss_total += float(loss.item()) * labels.size(0)
            preds = torch.argmax(logits, dim=1)
            correct += int((preds == labels).sum().item())
            total += int(labels.size(0))

    if total == 0:
        return 0.0, 0.0

    return loss_total / total, correct / total


def _train_epoch(model: nn.Module, loader, optimizer: Adam, device: torch.device) -> tuple[float, float]:
    model.train()
    criterion = nn.CrossEntropyLoss()

    loss_total = 0.0
    total = 0
    correct = 0

    for images, labels in loader:
        images = images.to(device)
        labels = labels.to(device)

        optimizer.zero_grad()
        logits = model(images)
        loss = criterion(logits, labels)
        loss.backward()
        optimizer.step()

        loss_total += float(loss.item()) * labels.size(0)
        preds = torch.argmax(logits, dim=1)
        correct += int((preds == labels).sum().item())
        total += int(labels.size(0))

    if total == 0:
        return 0.0, 0.0

    return loss_total / total, correct / total


def train_mobilenetv2(
    dataset_dir: Path,
    output_model_path: Path,
    output_meta_path: Path,
    image_size: int,
    batch_size: int,
    learning_rate: float,
    epochs_frozen: int,
    epochs_finetune: int,
) -> dict[str, object]:
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    train_loader, val_loader, class_names = create_dataloaders(
        dataset_dir=dataset_dir,
        image_size=image_size,
        batch_size=batch_size,
        val_split=0.2,
    )

    model = build_mobilenetv2_classifier(num_classes=len(class_names), freeze_base=True).to(device)

    best_val_acc = -1.0
    best_state = None
    history: list[dict[str, float]] = []

    optimizer = Adam((p for p in model.parameters() if p.requires_grad), lr=learning_rate)

    for epoch in range(epochs_frozen):
        train_loss, train_acc = _train_epoch(model, train_loader, optimizer, device)
        val_loss, val_acc = _evaluate(model, val_loader, device)
        history.append({"phase": 0, "epoch": float(epoch + 1), "train_acc": train_acc, "val_acc": val_acc})

        if val_acc > best_val_acc:
            best_val_acc = val_acc
            best_state = {k: v.cpu() for k, v in model.state_dict().items()}

    unfreeze_backbone(model)
    optimizer = Adam(model.parameters(), lr=learning_rate * 0.1)

    for epoch in range(epochs_finetune):
        train_loss, train_acc = _train_epoch(model, train_loader, optimizer, device)
        val_loss, val_acc = _evaluate(model, val_loader, device)
        history.append(
            {"phase": 1, "epoch": float(epoch + 1), "train_acc": train_acc, "val_acc": val_acc}
        )

        if val_acc > best_val_acc:
            best_val_acc = val_acc
            best_state = {k: v.cpu() for k, v in model.state_dict().items()}

    if best_state is not None:
        model.load_state_dict(best_state)

    output_model_path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), output_model_path)

    meta = {
        "class_names": class_names,
        "image_size": image_size,
        "best_val_acc": best_val_acc,
        "history": history,
    }
    output_meta_path.parent.mkdir(parents=True, exist_ok=True)
    output_meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")

    return {
        "model_path": str(output_model_path),
        "meta_path": str(output_meta_path),
        "best_val_acc": best_val_acc,
        "class_names": class_names,
    }
