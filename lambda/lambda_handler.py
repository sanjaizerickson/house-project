# lambda_handler.py
# AWS Lambda handler for FastAPI app
# This file is for AWS Lambda deployment ONLY
# Not used in Render deployment

from mangum import Mangum
from api import app  # Import your existing FastAPI app

# Mangum is an adapter that makes FastAPI work with AWS Lambda
# It converts Lambda events into HTTP requests that FastAPI understands
handler = Mangum(app)

"""
How it works:
1. Lambda receives event (API Gateway request)
2. Mangum converts it to ASGI format
3. FastAPI processes the request
4. Mangum converts response back to Lambda format
5. Lambda returns to API Gateway
6. API Gateway returns to client (Streamlit)

To use this:
1. Add 'mangum' to requirements.txt
2. Build Docker image with this file
3. Push to ECR
4. Create Lambda function with image
5. Point API Gateway to Lambda
6. Update Streamlit API_URL to API Gateway URL
"""
