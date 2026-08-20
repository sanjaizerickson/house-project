# AWS Lambda Deployment Guide

## Overview

This guide explains how to deploy your FastAPI house price prediction API to AWS Lambda as an alternative to Render.

**Status: LEARNING/REFERENCE ONLY**  
**Files in this guide are not used for current Render deployment.**

---

## Architecture Comparison

### Current Setup (Render):
```
Streamlit Cloud → Render (Docker container, always running) → Returns prediction
Cost: $0 (free tier)
Latency: ~100-300ms (always warm)
```

### AWS Lambda Setup:
```
Streamlit Cloud → API Gateway → Lambda (Docker container, on-demand) → Returns prediction
Cost: $0 (1M requests/month free)
Latency: ~500ms-2s (includes cold start)
```

---

## AWS Lambda Files

| File | Purpose | Used in Render? |
|------|---------|-----------------|
| `lambda_handler.py` | Lambda handler (wraps FastAPI with Mangum) | ❌ No |
| `requirements-lambda.txt` | Lambda-specific dependencies | ❌ No |
| `Dockerfile.lambda` | Lambda container image recipe | ❌ No |
| `.github/workflows/ecr-push.yml` | GitHub Actions to push to ECR | ❌ No |

---

## Setup Steps (If You Want to Try)

### Step 1: Prerequisites
```bash
# Install AWS CLI
winget install Amazon.AWSCLI

# Configure AWS credentials
aws configure
# Enter: Access Key ID, Secret Access Key, Region (us-east-1), Format (json)
```

### Step 2: Create ECR Repository
```bash
# Create repository for Lambda image
aws ecr create-repository --repository-name house-api-lambda --region us-east-1

# Output will include:
# "repositoryUri": "123456789012.dkr.ecr.us-east-1.amazonaws.com/house-api-lambda"
```

### Step 3: Build Lambda Docker Image
```bash
# Build using Lambda Dockerfile
docker build -f Dockerfile.lambda -t house-api-lambda:latest .

# Tag for ECR
docker tag house-api-lambda:latest 123456789012.dkr.ecr.us-east-1.amazonaws.com/house-api-lambda:latest
```

### Step 4: Push to ECR
```bash
# Login to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin 123456789012.dkr.ecr.us-east-1.amazonaws.com

# Push image
docker push 123456789012.dkr.ecr.us-east-1.amazonaws.com/house-api-lambda:latest
```

### Step 5: Create Lambda Function (AWS Console)

```
1. Go to: AWS Console → Lambda → Create function
2. Choose: Container image
3. Function name: house-price-api
4. Container image URI: [paste ECR URI from step 2]
5. Architecture: x86_64
6. Click: Create function

7. Configuration:
   • Memory: 512 MB (minimum for ML)
   • Timeout: 30 seconds
   • Ephemeral storage: 512 MB (default)
```

### Step 6: Create API Gateway

```
1. Go to: AWS Console → API Gateway → Create API
2. Choose: HTTP API (simpler, cheaper than REST)
3. Integration: Lambda function
4. Lambda function: house-price-api
5. API name: house-price-api-gateway
6. Deploy

7. You'll get a URL like:
   https://abc123xyz.execute-api.us-east-1.amazonaws.com
```

### Step 7: Update Streamlit Cloud

```
Streamlit Cloud → Settings → Secrets

Change:
API_URL = "https://house-project-api-docker.onrender.com"

To:
API_URL = "https://abc123xyz.execute-api.us-east-1.amazonaws.com"
```

### Step 8: Test

```
Streamlit app will now call:
https://abc123xyz.execute-api.us-east-1.amazonaws.com/predict

Flow:
User → Streamlit → API Gateway → Lambda → ECR Image → Prediction → User

First request: ~2 seconds (cold start)
Subsequent requests: ~500ms (warm)
After 15 min idle: Cold start again
```

---

## Cost Comparison

| Feature | Render Free | AWS Lambda Free Tier |
|---------|-------------|---------------------|
| **Requests** | Unlimited | 1,000,000/month |
| **Compute** | 750 hours/month | 400,000 GB-seconds |
| **Storage** | Included | 500 MB (ECR) |
| **Always on?** | ✅ Yes | ❌ No (on-demand) |
| **Cold start** | ❌ None | ✅ Yes (1-3s) |
| **Best for** | Low traffic, demo | High traffic, production |

---

## Key Differences

### Render (Current):
- ✅ Container always running (instant response)
- ✅ Simple deployment (git push)
- ✅ Free SSL, domain
- ❌ Spins down after 15 min inactivity (free tier)
- ❌ Limited to 1 instance (free tier)

### AWS Lambda:
- ✅ Scales automatically (0 to 1000s)
- ✅ Pay only for requests
- ✅ No "spin down" period
- ❌ Cold start latency (1-3s)
- ❌ More complex setup
- ❌ Need API Gateway for HTTP

---

## When to Use Lambda

### Use Lambda if:
- ✅ Expecting high traffic (>10,000 requests/month)
- ✅ Need auto-scaling
- ✅ Want to pay per use
- ✅ Cold start acceptable (1-3s delay)

### Keep Render if:
- ✅ Demo/portfolio project
- ✅ Low traffic (<1,000 requests/month)
- ✅ Want instant responses
- ✅ Prefer simple setup

---

## Mangum Adapter Explained

```python
# lambda_handler.py
from mangum import Mangum
from api import app

handler = Mangum(app)
```

**What Mangum does:**
1. Lambda receives event from API Gateway
2. Mangum converts Lambda event → HTTP request
3. FastAPI processes the HTTP request
4. FastAPI returns HTTP response
5. Mangum converts HTTP response → Lambda response
6. Lambda returns to API Gateway
7. API Gateway returns to client

**Without Mangum:**
- Lambda expects: `{"body": "...", "headers": {...}}`
- FastAPI expects: HTTP requests
- ❌ Incompatible!

**With Mangum:**
- ✅ Bridges the gap between Lambda and FastAPI

---

## GitHub Actions Automation

### Current: Render
```yaml
# .github/workflows/deploy.yml
Push → Validate → Trigger Render → Done
```

### Add: ECR + Lambda
```yaml
# .github/workflows/ecr-push.yml (currently in .gitignore)
Push → Build image → Push to ECR → Update Lambda → Done

# Requires GitHub Secrets:
# - AWS_ACCESS_KEY_ID
# - AWS_SECRET_ACCESS_KEY
# - AWS_REGION
# - ECR_REPOSITORY
```

---

## Summary

**Current Setup (Production):**
- ✅ Render hosts API (Docker)
- ✅ Streamlit Cloud hosts UI
- ✅ Working great for demo/portfolio

**Lambda Alternative (Learning):**
- 📚 Files created for learning
- 📚 Not used in current deployment
- 📚 In .gitignore (won't push to GitHub)
- 📚 Can enable if needed in future

**No action required!** Your current setup works perfectly. These files are just for understanding AWS Lambda deployment.

---

## Quick Decision Guide

```
┌─────────────────────────────────────────────────────┐
│         Should I Switch to Lambda?                  │
├─────────────────────────────────────────────────────┤
│                                                     │
│  Current traffic: <1000 requests/month             │
│  → Stick with Render ✅                             │
│                                                     │
│  Current traffic: >10,000 requests/month           │
│  → Consider Lambda ⚠️                               │
│                                                     │
│  Learning DevOps/AWS                               │
│  → Great practice! 📚                               │
│                                                     │
│  Building portfolio                                │
│  → Render is perfect ✅                             │
│                                                     │
└─────────────────────────────────────────────────────┘
```
