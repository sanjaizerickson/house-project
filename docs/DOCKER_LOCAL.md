# Local Docker Development

Run API and Streamlit together using Docker Compose.

## Quick Start

```powershell
# Start services
cd docker\local
docker-compose up

# Access
# API: http://localhost:8000/docs
# Streamlit: http://localhost:8501

# Stop
docker-compose down
```

## Architecture

```
API Container (:8000)          Streamlit Container (:8501)
├── FastAPI                    ├── Streamlit UI
├── src/api.py                 ├── src/app.py
├── data/model.pkl             └── ENV: API_URL=http://api:8000
└── Exposes /predict
         ↑
         └─── Docker Network: house-network
```

## Files

| File | Purpose |
|------|---------|
| `Dockerfile.api` | API container |
| `Dockerfile.streamlit` | UI container |
| `docker-compose.yml` | Orchestration |

## Commands

```powershell
# Rebuild after code changes
docker-compose build

# Run in background
docker-compose up -d

# View logs
docker-compose logs -f

# Stop and remove everything
docker-compose down --rmi all
```

## Troubleshooting

**Port in use:**
```powershell
# Change ports in docker-compose.yml
ports:
  - "8001:8000"  # Use 8001 instead of 8000
```

**Old code running:**
```powershell
docker-compose build --no-cache
docker-compose up
```

**Model not found:**
```
Ensure data/model.pkl exists in project root
```

## Development Workflow

1. Edit code in `src/`
2. `docker-compose build`
3. `docker-compose up`
4. Test at http://localhost:8501
5. Push to GitHub when ready

## Notes

- Local Docker files are in `docker/local/`
- Production uses `Dockerfile` in root (for Render)
- Streamlit Cloud deploys `src/app.py` directly (no Docker)
