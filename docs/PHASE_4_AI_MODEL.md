# Phase 4 - AI Model (MobileNetV2 + ONNX Runtime)

## Purpose
Add a practical malware image classification workflow with:
- MobileNetV2 transfer learning (ImageNet weights)
- Two-stage training (frozen backbone then fine-tuning)
- Best-model checkpoint saving
- ONNX export
- ONNX Runtime inference integrated into static scanning

## Folder Structure (Phase 4 additions)

```text
backend/
  app/
    ml/
      __init__.py
      dataset.py
      model.py
      train.py
      onnx_export.py
      inference.py
      cli.py
    services/
      model_inference.py
      static_scan.py
    schemas/
      analysis.py
    api/v1/
      router.py
    core/
      config.py
  artifacts/models/
  datasets/images/
  requirements.txt
  .env.example
docs/
  PHASE_4_AI_MODEL.md
```

## Dataset Format

Use directory-per-class format compatible with torchvision ImageFolder:

```text
backend/datasets/images/
  benign/
    sample1.png
    sample2.png
  malicious/
    malware1.png
    malware2.png
```

## Training Commands

From backend directory:

```powershell
.\.venv\Scripts\Activate.ps1
python -m app.ml.cli train \
  --dataset datasets/images \
  --checkpoint artifacts/models/mobilenetv2.pt \
  --metadata artifacts/models/model_metadata.json \
  --image-size 224 \
  --batch-size 16 \
  --lr 0.001 \
  --epochs-frozen 3 \
  --epochs-finetune 2
```

## ONNX Export Command

```powershell
python -m app.ml.cli export-onnx \
  --checkpoint artifacts/models/mobilenetv2.pt \
  --metadata artifacts/models/model_metadata.json \
  --onnx artifacts/models/mobilenetv2.onnx
```

## Runtime Inference Integration

- Static scan now attempts ONNX prediction using generated grayscale image.
- If ONNX model is unavailable, API still responds with model_prediction as null.
- Threat score blends YARA score with model confidence when prediction exists.

## API Endpoints Added

- GET /api/v1/model/status
- POST /api/v1/model/reload

## What To Test

1. Train and export model using commands above.
2. Call GET /api/v1/model/status and confirm model_exists true.
3. Upload sample to /api/v1/scan/static and verify model_prediction is populated.
4. Replace ONNX file with updated version and call POST /api/v1/model/reload.
5. Upload again and verify inference still works after reload.

## Notes

- Transfer learning uses ImageNet-pretrained MobileNetV2.
- Backbone is frozen in initial stage, then unfrozen for fine-tuning.
- Best validation model is persisted to checkpoint.
