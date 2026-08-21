# Local Development Docker Files

This folder contains Docker files for local development only.

## Files

- `Dockerfile.api` - API container for local testing
- `Dockerfile.streamlit` - Streamlit UI container for local testing  
- `docker-compose.yml` - Orchestrates both containers

## Usage

```powershell
# From this directory (docker/local/)
docker-compose up

# Or from project root:
docker-compose -f docker/local/docker-compose.yml up
```

## Note

**These files are NOT used for production deployment!**

Production uses:
- Render: `Dockerfile` (in project root)
- Streamlit Cloud: Deploys app.py directly (no Docker)

## Architecture

```
┌─────────────────────────────────────┐
│  Local Development Stack            │
├─────────────────────────────────────┤
│                                     │
│  ┌──────────┐     ┌──────────────┐ │
│  │   API    │     │  Streamlit   │ │
│  │  :8000   │◄────│    :8501     │ │
│  └──────────┘     └──────────────┘ │
│                                     │
│  Network: house-network             │
│  Communication: http://api:8000     │
│                                     │
└─────────────────────────────────────┘
```

## Testing

After running `docker-compose up`:

1. **API:** http://localhost:8000
   - Docs: http://localhost:8000/docs
   
2. **Streamlit:** http://localhost:8501
   - Uses API at http://api:8000 (Docker network)

## Cleanup

```powershell
# Stop containers
docker-compose down

# Remove images
docker-compose down --rmi all
```
