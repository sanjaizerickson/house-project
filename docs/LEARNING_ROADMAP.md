# Docker Learning Roadmap
## Complete Guide for Hands-On Practice with House Price Prediction Project

---

## Phase 1: Docker Locally (Learn Containerization)

**Goal**: Learn Docker basics by containerizing your existing app and running it locally.

**Time**: 2-3 days  
**Cost**: FREE  
**Prerequisites**: Install Docker Desktop for Windows

---

### Step 1.1: Install Docker Desktop

**What**: Docker Desktop is the tool that runs containers on Windows.

```bash
# Download from: https://www.docker.com/products/docker-desktop/
# Install and restart your computer
# Verify installation:
docker --version
docker-compose --version
```

**Expected output**: `Docker version 24.x.x` and `Docker Compose version v2.x.x`

---

### Step 1.2: Create Dockerfile for API

**What**: A Dockerfile is a recipe that tells Docker how to build your API container.

**Create file**: `Dockerfile.api`

```dockerfile
# Start from official Python 3.11 image
FROM python:3.11-slim

# Set working directory inside container
WORKDIR /app

# Copy dependency list first (Docker caching optimization)
COPY requirements.txt .

# Install Python packages
RUN pip install --no-cache-dir fastapi uvicorn scikit-learn pandas joblib

# Copy your code and model
COPY api.py .
COPY model.pkl .

# Tell Docker this container listens on port 8000
EXPOSE 8000

# Command to run when container starts
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
```

**One-liner explanation**: This file packages your API, Python, dependencies, and model into a single container image.

---

### Step 1.3: Create Dockerfile for Streamlit

**What**: Similar recipe for your Streamlit UI container.

**Create file**: `Dockerfile.streamlit`

```dockerfile
# Start from official Python 3.11 image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir streamlit requests

# Copy Streamlit app
COPY app.py .

# Streamlit uses port 8501
EXPOSE 8501

# Run Streamlit (with config to work in Docker)
CMD ["streamlit", "run", "app.py", "--server.address", "0.0.0.0"]
```

**One-liner explanation**: Packages your Streamlit UI into a container that can talk to the API container.

---

### Step 1.4: Create docker-compose.yml

**What**: Docker Compose lets you run multiple containers together with one command.

**Create file**: `docker-compose.yml`

```yaml
version: '3.8'

services:
  # API service
  api:
    build:
      context: .
      dockerfile: Dockerfile.api
    ports:
      - "8000:8000"  # Map container port 8000 to host port 8000
    container_name: house-api
    restart: unless-stopped

  # Streamlit service
  streamlit:
    build:
      context: .
      dockerfile: Dockerfile.streamlit
    ports:
      - "8501:8501"  # Map container port 8501 to host port 8501
    environment:
      - API_URL=http://api:8000  # Streamlit can reach API via Docker network
    depends_on:
      - api  # Start API before Streamlit
    container_name: house-streamlit
    restart: unless-stopped
```

**One-liner explanation**: Defines both containers and how they connect, so you run both with one command.

---

### Step 1.5: Update app.py to Use Environment Variable

**What**: Make Streamlit read the API URL from environment (Docker-friendly).

**Modify app.py** (around line 66):

```python
import os

# OLD:
# response = requests.post("https://house-project-api.onrender.com/predict", json=payload, timeout=10)

# NEW:
API_URL = os.getenv("API_URL", "https://house-project-api.onrender.com")
response = requests.post(f"{API_URL}/predict", json=payload, timeout=10)
```

**One-liner explanation**: Allows switching between Docker (http://api:8000) and production (Render URL) automatically.

---

### Step 1.6: Build and Run with Docker Compose

**What**: Build container images and start both services.

```bash
# Navigate to your project folder
cd "C:\Users\saanbazhagan\OneDrive - Deloitte (O365D)\Desktop\house price prediction"

# Build images (first time takes 2-5 minutes)
docker-compose build

# Start both containers
docker-compose up

# You should see logs from both API and Streamlit
# Open browser: http://localhost:8501
```

**One-liner explanation**: This command builds Docker images and starts your entire app stack.

---

### Step 1.7: Test Your Dockerized App

**What**: Verify everything works in containers.

```bash
# Open browser: http://localhost:8501 (Streamlit UI)
# Enter house details and click "Predict Price"
# Should get a prediction!

# Test API directly: http://localhost:8000 (FastAPI health check)
# Should see: {"message": "House Price Prediction API is running"}
```

**One-liner explanation**: Confirms both containers are running and communicating correctly.

---

### Step 1.8: Common Docker Commands

**What**: Essential commands for managing containers.

```bash
# Stop containers (Ctrl+C in terminal, then:)
docker-compose down

# Start in background (detached mode)
docker-compose up -d

# View running containers
docker ps

# View logs
docker-compose logs -f

# Stop and remove everything (including images)
docker-compose down --rmi all

# Rebuild after code changes
docker-compose up --build
```

**One-liner explanation**: These commands let you control, monitor, and troubleshoot your Docker containers.

---

### What You Learned in Phase 1:
- ✅ What Docker is and why it's useful
- ✅ How to write Dockerfiles
- ✅ How to use Docker Compose for multi-container apps
- ✅ Container networking (api service talks to streamlit)
- ✅ Environment variables for configuration
- ✅ Basic Docker commands

---

## Phase 2: Deploy Docker to Render (Optional Production Deployment)

**Goal**: Deploy your Dockerized app to Render's free tier.

**Time**: 1-2 hours  
**Cost**: FREE  
**Prerequisites**: Render account, GitHub repo

---

### Step 2.1: Create Single Dockerfile for Render

**What**: Render needs one Dockerfile (not separate files).

**Create file**: `Dockerfile` (for API only - Streamlit stays on Streamlit Cloud)

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY api.py model.pkl ./

EXPOSE 8000

CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
```

**One-liner explanation**: Single Dockerfile tells Render how to build your API container.

---

### Step 2.2: Push to GitHub

**What**: Render deploys from GitHub.

```bash
# Add Dockerfile
git add Dockerfile

# Commit
git commit -m "Add Dockerfile for Render deployment"

# Push to GitHub
git push origin main
```

**One-liner explanation**: Makes your Dockerfile available for Render to use.

---

### Step 2.3: Configure Render to Use Docker

**What**: Tell Render to use Dockerfile instead of detecting Python automatically.

**In Render Dashboard**:
1. Go to your `house-project-api` service
2. Settings → Build & Deploy
3. **Build Command**: Leave empty (Docker handles it)
4. **Start Command**: Leave empty (Dockerfile CMD handles it)
5. **Docker Command**: Auto-detected from Dockerfile
6. Save changes

**One-liner explanation**: Render detects Dockerfile and builds/runs your container automatically.

---

### Step 2.4: Deploy and Test

**What**: Render rebuilds using Docker.

```bash
# Render auto-deploys on git push
# Or manually: Dashboard → Manual Deploy

# Test after deployment:
# Visit: https://house-project-api.onrender.com
# Should see: {"message": "House Price Prediction API is running"}
```

**One-liner explanation**: Your API now runs in a Docker container on Render (still free tier).

---

### What You Learned in Phase 2:
- ✅ How to deploy Docker containers to cloud
- ✅ Render's Docker support
- ✅ Production containerized deployment
- ✅ Difference between local Docker and cloud Docker

---

## Complete Learning Checklist

### Docker Skills:
- [ ] Understand container vs virtual machine
- [ ] Write Dockerfiles
- [ ] Use Docker Compose for multi-container apps
- [ ] Understand Docker networking
- [ ] Know basic Docker commands
- [ ] Deploy containers to cloud (Render)

### DevOps Skills:
- [ ] Environment variables for configuration
- [ ] Local vs production setups
- [ ] Container orchestration basics
- [ ] Cloud deployment workflows

---

## Next Steps After Learning:

1. **Add CI/CD Pipeline** - Auto-deploy on git push using GitHub Actions
2. **Add Monitoring** - Track API usage and model performance
3. **Add Model Versioning** - Track different model versions
4. **Add Caching** - Speed up predictions with Redis
5. **Add Authentication** - Secure your API endpoints

---

## Resources:

- **Docker Docs**: https://docs.docker.com/get-started/
- **Docker Compose**: https://docs.docker.com/compose/
- **Render Docs**: https://docs.render.com/docker
- **FastAPI Docs**: https://fastapi.tiangolo.com/

---

## Troubleshooting:

### Docker issues:
```bash
# Reset Docker if things break
docker system prune -a
docker-compose down --rmi all --volumes
docker-compose up --build
```

### Port already in use:
```bash
# Find process using port 8000
netstat -ano | findstr :8000

# Kill process (replace PID)
taskkill /PID <process_id> /F
```

---

## Summary:

**Phase 1**: Learn Docker locally → Understand containerization  
**Phase 2**: Deploy Docker to Render → Production containers  

**Total Time**: 3-5 days  
**Total Cost**: FREE  
**Skills Gained**: Docker, containerization, cloud deployment, DevOps basics

**Result**: Portfolio-ready project with modern deployment practices and container orchestration!
