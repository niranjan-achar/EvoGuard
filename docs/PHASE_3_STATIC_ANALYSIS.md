# Phase 3 - Static Analysis Engine

## Purpose
Transform uploaded binaries into ML-usable static features using two complementary streams:
- Binary bytes to grayscale image representation
- PE header and section metadata extraction

A unified feature bundle is returned by the existing static scan endpoint.

## Folder Structure (Phase 3 additions)

```text
backend/
  app/
    services/
      binary_image.py
      pe_features.py
      feature_pipeline.py
      static_scan.py
    schemas/
      analysis.py
    core/
      config.py
  requirements.txt
  .env.example
docs/
  PHASE_3_STATIC_ANALYSIS.md
```

## Implementation Summary

1. binary_image.py
- Reads binary bytes
- Reshapes bytes into width-based matrix
- Persists grayscale PNG for CNN preprocessing

2. pe_features.py
- Uses pefile to parse PE headers/directories
- Extracts compact numerical features
- Handles non-PE samples gracefully (is_pe false)

3. feature_pipeline.py
- Runs both analyzers
- Builds a normalized feature bundle with:
  - image_path, image_width, image_height
  - pe_features
  - feature_vector for downstream model input

4. static_scan.py integration
- Adds static_features to API response
- Caches full response payload in Redis by SHA-256

## Run Instructions

1. Install dependencies (includes Pillow):

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Ensure env has Phase 3 keys:
- STATIC_IMAGE_DIR
- STATIC_IMAGE_WIDTH

3. Run API:

```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## What To Test

1. Upload a sample to /api/v1/scan/static and verify response now includes:
- static_features.image_path
- static_features.image_width
- static_features.image_height
- static_features.pe_features
- static_features.feature_vector

2. Confirm PNG artifact exists in STATIC_IMAGE_DIR.

3. Upload a non-PE binary with allowed extension and verify:
- static_features.pe_features.is_pe == false
- request still succeeds

4. Re-upload same sample and confirm from_cache is true.
