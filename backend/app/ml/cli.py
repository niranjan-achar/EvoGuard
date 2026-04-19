from __future__ import annotations

import argparse
from pathlib import Path

from app.ml.onnx_export import export_pytorch_to_onnx
from app.ml.train import train_mobilenetv2


def main() -> None:
    parser = argparse.ArgumentParser(description="Aegis-AI model pipeline")
    sub = parser.add_subparsers(dest="command", required=True)

    train_parser = sub.add_parser("train", help="Train MobileNetV2 classifier")
    train_parser.add_argument("--dataset", required=True, type=Path)
    train_parser.add_argument("--checkpoint", required=True, type=Path)
    train_parser.add_argument("--metadata", required=True, type=Path)
    train_parser.add_argument("--image-size", type=int, default=224)
    train_parser.add_argument("--batch-size", type=int, default=16)
    train_parser.add_argument("--lr", type=float, default=1e-3)
    train_parser.add_argument("--epochs-frozen", type=int, default=3)
    train_parser.add_argument("--epochs-finetune", type=int, default=2)

    export_parser = sub.add_parser("export-onnx", help="Export checkpoint to ONNX")
    export_parser.add_argument("--checkpoint", required=True, type=Path)
    export_parser.add_argument("--metadata", required=True, type=Path)
    export_parser.add_argument("--onnx", required=True, type=Path)

    args = parser.parse_args()

    if args.command == "train":
        result = train_mobilenetv2(
            dataset_dir=args.dataset,
            output_model_path=args.checkpoint,
            output_meta_path=args.metadata,
            image_size=args.image_size,
            batch_size=args.batch_size,
            learning_rate=args.lr,
            epochs_frozen=args.epochs_frozen,
            epochs_finetune=args.epochs_finetune,
        )
        print(result)
        return

    if args.command == "export-onnx":
        output = export_pytorch_to_onnx(
            checkpoint_path=args.checkpoint,
            metadata_path=args.metadata,
            onnx_output_path=args.onnx,
        )
        print({"onnx_path": str(output)})


if __name__ == "__main__":
    main()
