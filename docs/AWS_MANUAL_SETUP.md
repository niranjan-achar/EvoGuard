# AWS EC2 and S3 Manual Prerequisites (Phase 1 Planning)

## Purpose
Prepare AWS resources that will be used in later phases for GPU inference/training and secure object storage.

## 1. Create IAM Role for EC2

1. In IAM, create role with trusted entity as EC2.
2. Attach minimum policies:
- AmazonS3ReadOnlyAccess (temporary for setup)
- CloudWatchAgentServerPolicy
3. Replace broad S3 access in later phases with bucket-scoped custom policy.

## 2. Create S3 Buckets

Create two buckets (unique names):
- aegis-ai-dataset
- aegis-ai-models

Recommended settings:
- Enable versioning
- Enable server-side encryption (SSE-S3 or SSE-KMS)
- Block public access on all settings

CLI example:

```powershell
aws s3api create-bucket --bucket aegis-ai-dataset --region us-east-1
aws s3api create-bucket --bucket aegis-ai-models --region us-east-1
aws s3api put-bucket-versioning --bucket aegis-ai-dataset --versioning-configuration Status=Enabled
aws s3api put-bucket-versioning --bucket aegis-ai-models --versioning-configuration Status=Enabled
```

## 3. Launch EC2 GPU Instance (for Phase 8)

Recommended baseline:
- Instance: g4dn.xlarge (NVIDIA T4)
- OS: Ubuntu 22.04 LTS
- Storage: 150 GB gp3
- Security group inbound:
  - 22 from your IP
  - 80/443 from trusted ranges
  - 8000 and 5173 only during development, restricted by IP

## 4. Attach IAM Role to EC2

Attach the role from step 1 to the EC2 instance.

## 5. Install Base Packages

```bash
sudo apt update
sudo apt install -y git docker.io docker-compose-plugin python3-venv build-essential
sudo usermod -aG docker $USER
```

Re-login after adding user to docker group.

## 6. Verify AWS Access on EC2

```bash
aws sts get-caller-identity
aws s3 ls
```

If this succeeds without static keys, IAM role attachment is correct.
