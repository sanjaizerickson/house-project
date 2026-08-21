# Docker Learning Guide

Hands-on Docker practice with this project.

## Prerequisites

```powershell
# Install Docker Desktop
# Download: https://www.docker.com/products/docker-desktop/
# Verify:
docker --version
docker-compose --version
```

## Core Concepts

**Docker Image:** Blueprint for your app (like a template)  
**Docker Container:** Running instance of an image (like an app process)  
**Dockerfile:** Recipe to build an image  
**docker-compose:** Tool to run multiple containers together

## Phase 1: Local Docker

### Build Single Container (API)

```powershell
# Build image
docker build -f docker/local/Dockerfile.api -t house-api .

# Run container
docker run -p 8000:8000 house-api

# Test
curl http://localhost:8000
```

### Build Both Containers

```powershell
cd docker/local
docker-compose up
```

**What happens:**
1. Builds API image (FastAPI + model.pkl)
2. Builds Streamlit image (UI)
3. Creates Docker network
4. Starts both containers
5. Links them via `API_URL=http://api:8000`

### Common Commands

```powershell
# Stop containers
docker-compose down

# Rebuild
docker-compose build

# View logs
docker-compose logs -f

# Run in background
docker-compose up -d
```

## Phase 2: Production Deployment

### Render (Current Setup)

```
1. Push to GitHub
2. Render watches repo
3. Render builds Dockerfile (root)
4. Deploys container
5. Live at: house-project-api-docker.onrender.com
```

**Key File:** `Dockerfile` (in root)

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY src/api.py ./src/
COPY data/model.pkl ./data/
CMD ["uvicorn", "src.api:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Understanding Dockerfiles

### Dockerfile.api (Local)

```dockerfile
FROM python:3.11-slim          # Base image
WORKDIR /app                    # Set working directory
COPY requirements.txt .         # Copy dependency list
RUN pip install -r requirements.txt  # Install dependencies
COPY src/api.py ./src/          # Copy source code
COPY data/model.pkl ./data/     # Copy model
EXPOSE 8000                     # Document port
CMD ["uvicorn", ...]            # Start command
```

**Layer Caching:** Docker caches each step. If `requirements.txt` doesn't change, Docker reuses the cached layer → faster builds.

## docker-compose.yml Explained

```yaml
services:
  api:
    build:
      context: ../..              # Project root
      dockerfile: docker/local/Dockerfile.api
    ports:
      - "8000:8000"               # Host:Container
    networks:
      - house-network
      
  streamlit:
    build:
      context: ../..
      dockerfile: docker/local/Dockerfile.streamlit
    ports:
      - "8501:8501"
    environment:
      - API_URL=http://api:8000   # Streamlit connects to API
    depends_on:
      - api                       # Start API first
    networks:
      - house-network

networks:
  house-network:
    driver: bridge                # Creates internal network
```

**Bridge Network:** Containers communicate using service names (e.g., `http://api:8000`)

## Troubleshooting

**Port in use:**
```powershell
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

**Old code running:**
```powershell
docker-compose build --no-cache
```

**View container logs:**
```powershell
docker-compose logs api
docker-compose logs streamlit
```

## Best Practices

1. **.dockerignore:** Exclude unnecessary files
   ```
   house/
   __pycache__/
   .env
   .git/
   ```

2. **Multi-stage builds:** Reduce image size (advanced)

3. **Layer ordering:** Put frequently changing files last

4. **Environment variables:** Don't hardcode secrets

## Next Steps

- Deploy to AWS Lambda (see AWS_LAMBDA_GUIDE.md)
- Learn Kubernetes for orchestration
- Implement health checks
- Add monitoring (Prometheus/Grafana)
