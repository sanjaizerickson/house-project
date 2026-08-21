# AWS Lambda Deployment

Deploy API to AWS Lambda as alternative to Render.

**Status:** Optional - For learning AWS ecosystem

## Current Setup

✅ **Production:** Render (Docker) + Streamlit Cloud  
📚 **Lambda:** Alternative deployment (this guide)

## When to Use Lambda

**Use Lambda if:**
- Traffic > 10,000 requests/month
- Need auto-scaling
- Building enterprise app

**Keep Render if:**
- Portfolio/demo project
- Low traffic
- Simple deployment preferred

## Quick Deployment

### 1. Prerequisites

```powershell
# Install AWS CLI
winget install Amazon.AWSCLI

# Configure
aws configure
```

### 2. Build Container

```powershell
docker build -f lambda/Dockerfile.lambda -t house-api-lambda .
```

### 3. Push to ECR

```powershell
# Create repository
aws ecr create-repository --repository-name house-api-lambda --region us-east-1

# Login (replace account ID)
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin 123456789012.dkr.ecr.us-east-1.amazonaws.com

# Tag and push
docker tag house-api-lambda:latest 123456789012.dkr.ecr.us-east-1.amazonaws.com/house-api-lambda:latest
docker push 123456789012.dkr.ecr.us-east-1.amazonaws.com/house-api-lambda:latest
```

### 4. Create Lambda Function

AWS Console → Lambda → Create function:
- Type: Container image
- Name: house-price-api
- Image URI: [from ECR]
- Memory: 512 MB
- Timeout: 30 seconds

### 5. Create API Gateway

AWS Console → API Gateway → HTTP API:
- Integration: Lambda function
- Select: house-price-api
- Deploy
- Copy Invoke URL

### 6. Update Streamlit

Streamlit Cloud Secrets:
```toml
API_URL = "https://abc123.execute-api.us-east-1.amazonaws.com"
```

## Architecture

```
Streamlit Cloud
    ↓
API Gateway (HTTPS)
    ↓
Lambda Function (Container)
├── Mangum (adapter)
├── FastAPI
└── data/model.pkl
```

## Cost Comparison

| Service | Free Tier | After Free Tier |
|---------|-----------|-----------------|
| **Render** | Always free | N/A |
| **Lambda** | 1M requests/month | ~$0.20/1M requests |
| **ECR** | 500 MB storage | ~$0.10/GB/month |
| **API Gateway** | 1M calls/month | ~$1.00/1M calls |

## Files

All Lambda files in `lambda/` folder:
- `Dockerfile.lambda` - Container for Lambda runtime
- `lambda_handler.py` - Mangum adapter (FastAPI → Lambda)
- `requirements-lambda.txt` - Lambda dependencies

## Testing Locally

```powershell
# Run Lambda emulator
docker run -p 9000:8080 house-api-lambda:latest

# Test
curl "http://localhost:9000/2015-03-31/functions/function/invocations" -d '{}'
```

## Troubleshooting

**Cold start too slow:**
- Use Provisioned Concurrency (costs extra)
- Optimize Docker image size

**Timeout:**
- Increase timeout in Lambda settings (max 15 minutes)

**Can't import modules:**
- Check Dockerfile.lambda includes all dependencies

## Key Differences: Render vs Lambda

| Aspect | Render | Lambda |
|--------|--------|--------|
| **Setup** | Easy | Complex |
| **Always On** | Yes | No (cold start) |
| **Scaling** | 1 instance | Auto (0-1000s) |
| **Best For** | Portfolio | Production scale |

## Notes

- Lambda files don't affect Render deployment
- Can run both simultaneously
- Lambda good for learning AWS
- Render simpler for small projects
