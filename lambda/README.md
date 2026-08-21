# AWS Lambda Deployment Files

This folder contains files for deploying the API to AWS Lambda (alternative to Render).

**Status:** Learning/reference only - not used in current production deployment

## Files

| File | Purpose |
|------|---------|
| `Dockerfile.lambda` | Container image for AWS Lambda |
| `lambda_handler.py` | Mangum adapter (FastAPI → Lambda) |
| `requirements-lambda.txt` | Lambda-specific dependencies |

## Current Production Setup

✅ **Active:** Render (Docker) + Streamlit Cloud  
📚 **This folder:** AWS Lambda alternative (for learning)

## When to Use

Consider Lambda if:
- Traffic exceeds 10,000 requests/month
- Need auto-scaling beyond free tier
- Want to learn AWS ecosystem
- Building enterprise-scale app

Keep Render if:
- Demo/portfolio project (current use case)
- Low traffic
- Want simple deployment

## Quick Start

See [docs/AWS_LAMBDA_GUIDE.md](../docs/AWS_LAMBDA_GUIDE.md) for complete setup instructions.

### Prerequisites

```bash
# Install AWS CLI
winget install Amazon.AWSCLI

# Configure credentials
aws configure
```

### Build & Push to ECR

```powershell
# Build Lambda image
docker build -f Dockerfile.lambda -t house-api-lambda .

# Tag for ECR
docker tag house-api-lambda:latest 123456.dkr.ecr.us-east-1.amazonaws.com/house-api-lambda:latest

# Login to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin 123456.dkr.ecr.us-east-1.amazonaws.com

# Push
docker push 123456.dkr.ecr.us-east-1.amazonaws.com/house-api-lambda:latest
```

### Create Lambda Function

1. AWS Console → Lambda → Create function
2. Choose: Container image
3. Image URI: [from ECR]
4. Memory: 512 MB
5. Timeout: 30 seconds

### Create API Gateway

1. AWS Console → API Gateway → HTTP API
2. Integration: Lambda function
3. Deploy
4. Update Streamlit secrets with API Gateway URL

## Architecture

```
┌────────────────────────────────────────────┐
│  AWS Lambda Architecture                   │
├────────────────────────────────────────────┤
│                                            │
│  Streamlit Cloud                           │
│        ↓                                   │
│  API Gateway                               │
│  (https://abc.execute-api...)              │
│        ↓                                   │
│  AWS Lambda Function                       │
│  ├─ Pulls: ECR image                       │
│  ├─ Runs: Mangum + FastAPI                 │
│  └─ Returns: Prediction                    │
│                                            │
└────────────────────────────────────────────┘
```

## Cost

- **Lambda:** 1M requests/month free
- **ECR:** 500 MB storage free
- **API Gateway:** 1M calls/month free

After free tier: ~$0.20 per 1M requests

## Comparison

| Feature | Current (Render) | Lambda |
|---------|------------------|--------|
| **Setup** | ⭐ Easy | ⭐⭐⭐⭐ Complex |
| **Cost** | $0 (free tier) | $0 (1M requests/month) |
| **Scaling** | 1 instance | Auto (0-1000s) |
| **Latency** | 200-500ms | 500ms-2s (cold start) |
| **Best for** | Portfolio/demo | Production scale |

## Notes

- Files in this folder do NOT affect current production
- Safe to modify and experiment
- Can deploy to Lambda without affecting Render
- See main guide for detailed comparison

## Links

- [Complete Setup Guide](../docs/AWS_LAMBDA_GUIDE.md)
- [Production Architecture](../docs/PROJECT_FLOW.md)
- [Docker Learning](../docs/LEARNING_ROADMAP.md)
