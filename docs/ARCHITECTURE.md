# Project Architecture

## System Overview

ML-powered house price prediction with FastAPI backend and Streamlit frontend.

**Production:** Render (Docker) + Streamlit Cloud

## File Structure

```
src/
├── api.py          # FastAPI backend with ML model
├── app.py          # Streamlit UI
└── train.py        # Model training script

data/
├── model.pkl       # Trained RandomForestRegressor (5MB)
└── new_data.csv    # Training dataset
```

## Component Responsibilities

### train.py
- Loads `data/new_data.csv`
- Trains RandomForestRegressor
- Saves `data/model.pkl`
- **Usage:** One-time training or retraining

### api.py (Production Backend)
- Loads `data/model.pkl` at startup
- FastAPI with 2 endpoints:
  - `GET /` - Health check
  - `POST /predict` - Price prediction
- Input: 11 house features (area, bedrooms, bathrooms, etc.)
- Output: `{"predicted_price": 4500000.0}`

### app.py (Production Frontend)
- Streamlit UI with form inputs
- Converts UI selections to numeric values
- Sends POST to `/predict`
- Displays predicted price

## Data Flow

```
User Input
    ↓
Streamlit Form (src/app.py)
    ↓
POST /predict → FastAPI (src/api.py)
    ↓
model.predict() → data/model.pkl
    ↓
Response: {"predicted_price": 6080340.0}
    ↓
Display Result
```

## API Payload Format

```json
{
  "area": 2000,
  "bedrooms": 3,
  "bathrooms": 2,
  "stories": 2,
  "mainroad": 1,
  "guestroom": 0,
  "basement": 1,
  "hotwaterheating": 0,
  "airconditioning": 1,
  "parking": 1,
  "furnishingstatus": 1
}
```

**Encoding:**
- Yes/No → 1/0
- Furnishing: Unfurnished=0, Semi-Furnished=1, Fully-Furnished=2

## Deployment Architecture

```
GitHub Push
    ↓
GitHub Actions (validates files)
    ↓
Render (Docker) - API
https://house-project-api-docker.onrender.com
    ↑
Streamlit Cloud - Frontend
https://house-price-prediction-docker-render.streamlit.app
```

**CI/CD Flow:**
1. Push to GitHub
2. GitHub Actions validates: src/api.py, data/model.pkl, Dockerfile
3. On pass: Render auto-deploys Docker container
4. Streamlit Cloud uses src/app.py with API_URL secret

## Environment Variables

**Local (.env):**
```env
API_URL=http://localhost:8000
```

**Streamlit Cloud (Secrets):**
```toml
API_URL = "https://house-project-api-docker.onrender.com"
```

**Render:**
```
PORT=10000  # Auto-configured
```

## Key Files

- `Dockerfile` (root) - Production Render deployment
- `src/__init__.py` - Makes src/ a Python package
- `data/__init__.py` - Makes data/ a Python package
- `.github/workflows/deploy.yml` - CI validation
- `requirements.txt` - Python dependencies
