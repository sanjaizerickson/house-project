# AWS Lambda Deployment Guide

## Overview

This guide explains how to deploy your FastAPI house price prediction API to AWS Lambda as an alternative to Render.

**Status: LEARNING/REFERENCE ONLY**  
**Files in this guide are not used for current Render deployment.**

---

## Current Production Setup (What You Have Now)

### Architecture:
```
┌────────────────────────────────────────────────────────────┐
│                CURRENT PRODUCTION FLOW                     │
├────────────────────────────────────────────────────────────┤
│                                                            │
│  Developer PC                                              │
│      ↓ git push                                            │
│                                                            │
│  GitHub Repository (house-project)                         │
│      ├─ Dockerfile (for Render)                           │
│      ├─ api.py (FastAPI)                                   │
│      ├─ model.pkl (ML model)                               │
│      └─ .github/workflows/deploy.yml                       │
│      ↓                                                     │
│                                                            │
│  GitHub Actions (Validation)                               │
│      ├─ Validates critical files ✅                        │
│      ├─ Sets CI status to GitHub API                      │
│      └─ Duration: ~30s                                     │
│      ↓                                                     │
│                                                            │
│  Render (Auto-Deploy After CI Checks Pass)                 │
│      ├─ Watches GitHub for CI status                      │
│      ├─ Waits for validation to pass                      │
│      ├─ Pulls code from GitHub                            │
│      ├─ Builds Docker image (on Render servers)           │
│      ├─ Deploys container                                 │
│      └─ Duration: ~50s                                     │
│      ↓                                                     │
│                                                            │
│  Production API                                            │
│  https://house-project-api-docker.onrender.com            │
│      ↑                                                     │
│                                                            │
│  Streamlit Cloud                                           │
│  https://house-price-fastapi-docker.streamlit.app         │
│      ↑                                                     │
│                                                            │
│  End Users                                                 │
│                                                            │
└────────────────────────────────────────────────────────────┘

Cost: $0 (free tiers)
Deployment: Automatic (CI-gated)
Latency: ~200-500ms (always warm)
Uptime: Spins down after 15min inactivity (free tier)
```

---

## AWS Lambda Alternative Architecture

### With ECR + Lambda:
```
┌────────────────────────────────────────────────────────────┐
│                AWS LAMBDA FLOW                             │
├────────────────────────────────────────────────────────────┤
│                                                            │
│  Developer PC                                              │
│      ↓ git push                                            │
│                                                            │
│  GitHub Repository (house-project)                         │
│      ├─ Dockerfile.lambda (for Lambda)                     │
│      ├─ lambda_handler.py (Mangum adapter)                 │
│      ├─ api.py (FastAPI)                                   │
│      ├─ model.pkl (ML model)                               │
│      └─ .github/workflows/ecr-push.yml                     │
│      ↓                                                     │
│                                                            │
│  GitHub Actions (Build & Push)                             │
│      ├─ Builds Docker image                                │
│      ├─ Pushes to AWS ECR                                  │
│      └─ Duration: ~3-5min                                  │
│      ↓                                                     │
│                                                            │
│  AWS ECR (Elastic Container Registry)                      │
│      ├─ Stores Docker image                                │
│      ├─ house-api-lambda:latest (700MB)                    │
│      └─ Private repository                                 │
│      ↓                                                     │
│                                                            │
│  AWS Lambda Function                                       │
│      ├─ Pulls image from ECR                               │
│      ├─ Runs on-demand (cold start: 1-3s)                  │
│      ├─ Auto-scales (0 to 1000s)                           │
│      └─ Timeout: 30s max                                   │
│      ↓                                                     │
│                                                            │
│  API Gateway (HTTP API)                                    │
│  https://abc123.execute-api.us-east-1.amazonaws.com       │
│      ↑                                                     │
│                                                            │
│  Streamlit Cloud                                           │
│  https://house-price-fastapi-docker.streamlit.app         │
│      ↑                                                     │
│                                                            │
│  End Users                                                 │
│                                                            │
└────────────────────────────────────────────────────────────┘

Cost: $0 (1M requests/month free)
Deployment: Via GitHub Actions to ECR
Latency: ~500ms-2s (includes cold start)
Uptime: On-demand (no spin down, but cold starts)
```

---

## Detailed Comparison

### Deployment Pipeline:

| Stage | Current (Render) | AWS Lambda Alternative |
|-------|------------------|------------------------|
| **Code Push** | git push to GitHub | git push to GitHub |
| **Validation** | GitHub Actions (30s) | GitHub Actions (30s) |
| **Build Location** | Render servers | GitHub Actions runners |
| **Image Storage** | Render internal | AWS ECR (you control) |
| **Image Size** | ~700MB | ~700MB (same Dockerfile) |
| **Deploy Method** | Auto-Deploy (After CI) | Manual or auto-update Lambda |
| **Total Time** | ~80s (validation + build) | ~5min (build + push + deploy) |

### Runtime Comparison:

| Aspect | Current (Render) | AWS Lambda |
|--------|------------------|------------|
| **Container Type** | Always running | On-demand |
| **Cold Start** | None (always warm) | 1-3 seconds |
| **Warm Latency** | 200-500ms | 200-500ms |
| **Scaling** | 1 instance (free tier) | Auto-scales to 1000s |
| **Timeout** | No limit | 30s max (configurable) |
| **Memory** | 512MB (free tier) | 512MB-10GB (configurable) |

### Cost Comparison:

| Feature | Render Free | AWS Lambda Free Tier | After Free Tier |
|---------|-------------|----------------------|-----------------|
| **Requests** | Unlimited | 1,000,000/month | $0.20 per 1M |
| **Compute** | 750 hrs/month | 400,000 GB-seconds | $0.0000166667/GB-second |
| **Storage** | Included | 500 MB (ECR) | $0.10/GB/month |
| **Build Minutes** | Unlimited | N/A (you build locally) | N/A |
| **Always On** | Yes (spins down) | No (on-demand) | - |

### Development Experience:

| Task | Current (Render) | AWS Lambda |
|------|------------------|------------|
| **Setup Complexity** | ⭐ Easy | ⭐⭐⭐⭐ Complex |
| **Deployment** | ⭐ Automatic | ⭐⭐⭐ Manual/GitHub Actions |
| **Debugging** | ⭐⭐ Logs in Render | ⭐⭐⭐ CloudWatch Logs |
| **Monitoring** | ⭐⭐ Basic | ⭐⭐⭐⭐ CloudWatch detailed |
| **Local Testing** | ⭐⭐⭐ docker-compose | ⭐⭐⭐ SAM CLI |
| **CI/CD** | ⭐⭐⭐ Built-in | ⭐⭐⭐⭐ Full control |

---

## CI/CD Pipeline Comparison

### Current Production CI/CD (Render):

```yaml
# .github/workflows/deploy.yml
name: Test and Deploy to Render

Workflow:
1. Trigger: Push to main branch
2. Validate critical files (api.py, model.pkl, Dockerfile)
3. If validation passes:
   • CI status posted to GitHub API
   • Render Auto-Deploy detects CI pass
   • Render pulls code and builds
   • Automatic deployment

Result: Single validated deployment
Duration: ~80 seconds (30s validation + 50s build/deploy)
```

### AWS Lambda CI/CD (Proposed):

```yaml
# .github/workflows/ecr-push.yml
name: Build and Push to AWS ECR

Workflow:
1. Trigger: Push to main branch (on Dockerfile changes)
2. Build Docker image on GitHub Actions runner
3. Tag image with commit SHA + latest
4. Push image to AWS ECR
5. (Optional) Update Lambda function with new image

Result: Image ready in ECR, manual or auto Lambda update
Duration: ~5 minutes (build 3min + push 2min)

Additional setup needed:
• AWS credentials in GitHub secrets
• ECR repository created
• Lambda function configured
• API Gateway set up
```

---

## When to Switch from Render to Lambda

### Stick with Render (Current Setup) if:
```
✅ Traffic < 1,000 requests/month
✅ Demo or portfolio project
✅ Want simple, zero-config deployment
✅ Prefer always-warm responses
✅ Don't want to manage AWS services
✅ Free tier sufficient

Your current use case: Portfolio/Demo ✅ Perfect for Render!
```

### Consider Lambda if:
```
⚠️ Traffic > 10,000 requests/month
⚠️ Need auto-scaling beyond 1 instance
⚠️ Want pay-per-request pricing
⚠️ Building production enterprise app
⚠️ Already using AWS ecosystem
⚠️ Cold start delay acceptable

When: Future growth, production scale needed
```

---

## Migration Path (If Needed Later)

### Phase 1: Keep Both Running (Test)
```
1. Deploy to Lambda (following steps in this guide)
2. Keep Render deployment active
3. Point 10% of traffic to Lambda (test)
4. Monitor: performance, cost, errors
5. Compare: Render vs Lambda metrics
```

### Phase 2: Gradual Migration
```
1. Increase Lambda traffic: 10% → 50% → 100%
2. Update Streamlit secrets:
   From: API_URL = "https://house-project-api-docker.onrender.com"
   To:   API_URL = "https://abc123.execute-api.us-east-1.amazonaws.com"
3. Monitor for issues
```

### Phase 3: Decommission Render
```
1. Lambda stable for 1 week
2. Delete Render service
3. Save $0/month (both were free anyway 😄)
4. But gain: Better scaling, AWS experience
```

---

## Current Files in Repository

### Production Files (Active):
```
✅ Dockerfile                    # Render deployment
✅ api.py                        # FastAPI application
✅ model.pkl                     # ML model
✅ requirements.txt              # Dependencies
✅ .github/workflows/deploy.yml  # CI/CD validation
✅ PROJECT_FLOW.md               # Documentation
✅ LEARNING_ROADMAP.md           # Docker learning guide
```

### Learning Files (Not Deployed):
```
📚 Dockerfile.lambda             # Lambda container recipe
📚 lambda_handler.py             # Mangum adapter for Lambda
📚 requirements-lambda.txt       # Lambda dependencies
📚 .github/workflows/ecr-push.yml # ECR push automation
📚 AWS_LAMBDA_GUIDE.md           # This file
📚 Dockerfile.api                # Local Docker Compose
📚 Dockerfile.streamlit          # Local Docker Compose
📚 docker-compose.yml            # Local development

Status: In .gitignore, for learning only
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
┌─────────────────────────────────────────────────────────────┐
│         Should I Switch to Lambda?                          │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Current traffic: <1000 requests/month                     │
│  → Stick with Render ✅                                     │
│                                                             │
│  Current traffic: >10,000 requests/month                   │
│  → Consider Lambda ⚠️                                       │
│                                                             │
│  Learning DevOps/AWS                                       │
│  → Great practice! 📚                                       │
│                                                             │
│  Building portfolio                                        │
│  → Render is perfect ✅                                     │
│                                                             │
│  Current setup working well?                               │
│  → Don't fix what isn't broken ✅                           │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## Quick Reference: Render vs Lambda

### Render (Your Current Choice) ✅

**Pros:**
- ✅ Zero-config deployment (git push = deploy)
- ✅ No AWS account needed
- ✅ Always warm (no cold starts)
- ✅ Simple CI/CD (GitHub Actions → Render)
- ✅ Free SSL certificate
- ✅ Free .onrender.com domain
- ✅ Perfect for demos and portfolios

**Cons:**
- ⚠️ Spins down after 15 min inactivity (free tier)
- ⚠️ Limited to 1 instance (free tier)
- ⚠️ Can't auto-scale beyond free tier limits

**Best For:** Small projects, portfolios, demos, simple deployment

---

### AWS Lambda (Alternative)

**Pros:**
- ✅ Auto-scales (0 to 1000s of instances)
- ✅ Pay only for requests (true serverless)
- ✅ No spin-down period
- ✅ Full AWS ecosystem access
- ✅ CloudWatch monitoring and logs
- ✅ Production-grade infrastructure

**Cons:**
- ⚠️ Cold start latency (1-3 seconds)
- ⚠️ More complex setup (ECR, Lambda, API Gateway)
- ⚠️ Requires AWS account and credentials
- ⚠️ Need to manage IAM permissions
- ⚠️ Steeper learning curve

**Best For:** Production apps, high traffic, enterprise scale

---

## Current vs Proposed Architecture Summary

| Component | Current (Render) | AWS Alternative |
|-----------|------------------|-----------------|
| **Frontend** | Streamlit Cloud | Streamlit Cloud (no change) |
| **API** | Render Docker container | AWS Lambda + ECR |
| **Gateway** | Built-in (Render URL) | AWS API Gateway |
| **CI/CD** | GitHub Actions → Render | GitHub Actions → ECR → Lambda |
| **Image Registry** | Render internal | AWS ECR (you control) |
| **Monitoring** | Render dashboard | AWS CloudWatch |
| **Cost** | $0 (free tier) | $0 (1M requests/month free) |
| **Deployment Time** | 80 seconds | 5 minutes |
| **Latency** | 200-500ms | 500ms-2s (cold start) |
| **Scaling** | 1 instance | Auto-scales |

---

## Summary

**Your Current Setup is Production-Ready!** ✅

```
What you have now:
├─ GitHub Actions: CI validation
├─ Render: Auto-deploy after CI pass
├─ Streamlit Cloud: Frontend hosting
├─ Single deployment per push
├─ Clean, validated pipeline
└─ Total cost: $0

This is perfect for:
• Portfolio projects
• Demo applications  
• Low to medium traffic
• Simple deployment needs

No need to change unless:
• Traffic exceeds free tier limits
• Need advanced AWS features
• Want to learn AWS ecosystem
• Require enterprise-scale infrastructure
```

**Keep using Render!** Switch to Lambda only when you truly need its advanced features. Your current setup is excellent for your use case. 🎯
