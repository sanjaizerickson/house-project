# 🏠 House Price Prediction

Machine learning project for predicting house prices using Random Forest Regressor. Deployed with FastAPI backend and Streamlit frontend.

## 🚀 Live Deployment

- **API:** [https://house-project-api-docker.onrender.com](https://house-project-api-docker.onrender.com)
- **Frontend:** [https://house-price-prediction-docker-render.streamlit.app](https://house-price-prediction-docker-render.streamlit.app)

## 📁 Project Structure

```
house-project/
├── src/                          # Source code
│   ├── api.py                    # FastAPI backend
│   ├── app.py                    # Streamlit frontend
│   └── train.py                  # Model training script
│
├── data/                         # Data files
│   ├── model.pkl                 # Trained ML model (5MB)
│   └── new_data.csv              # Training dataset
│
├── docker/                       # Docker configurations
│   └── local/                    # Local development
│       ├── Dockerfile.api        # API container
│       ├── Dockerfile.streamlit  # Streamlit container
│       └── docker-compose.yml    # Orchestration
│
├── lambda/                       # AWS Lambda deployment (optional)
│   ├── Dockerfile.lambda         # Lambda container
│   ├── lambda_handler.py         # Lambda adapter
│   └── requirements-lambda.txt   # Lambda dependencies
│
├── docs/                         # Documentation
│   ├── ARCHITECTURE.md           # Architecture & flow
│   ├── DOCKER_LEARNING.md        # Docker guide
│   ├── DOCKER_LOCAL.md           # Local Docker setup
│   └── AWS_LAMBDA.md             # Lambda deployment
│
├── .github/workflows/            # CI/CD
│   └── deploy.yml                # GitHub Actions validation
│
├── Dockerfile                    # Production (Render deployment)
├── requirements.txt              # Python dependencies
└── .env                          # Environment variables (local only)
```

## 🛠️ Tech Stack

### Backend (API)
- **Framework:** FastAPI
- **Server:** Uvicorn
- **ML Model:** scikit-learn (RandomForestRegressor)
- **Deployment:** Render (Docker)

### Frontend (UI)
- **Framework:** Streamlit
- **Deployment:** Streamlit Cloud

### Infrastructure
- **Containerization:** Docker, Docker Compose
- **CI/CD:** GitHub Actions
- **Version Control:** Git, GitHub

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Production Architecture                   │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│   Streamlit Cloud (Frontend)                                │
│   https://house-price-prediction-docker-render.streamlit.app│
│                         │                                    │
│                         ▼                                    │
│                   [API Request]                              │
│                         │                                    │
│                         ▼                                    │
│   Render (Docker Backend)                                    │
│   https://house-project-api-docker.onrender.com             │
│   ├─ FastAPI Application                                    │
│   ├─ ML Model (model.pkl)                                   │
│   └─ Auto-Deploy After CI Checks Pass                       │
│                         ▲                                    │
│                         │                                    │
│                   GitHub Actions                             │
│                   (Validates on push)                        │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### 1. Clone Repository
```bash
git clone https://github.com/sanjaizerickson/house-project.git
cd house-project
```

### 2. Local Development (Python)

```bash
# Create virtual environment
python -m venv house
house\Scripts\activate  # Windows
source house/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Run API
cd src
uvicorn api:app --reload --port 8000

# Run Streamlit (new terminal)
cd src
streamlit run app.py
```

### 3. Local Development (Docker)

```bash
# Navigate to Docker local folder
cd docker/local

# Start both API and Streamlit
docker-compose up

# Access services
# API: http://localhost:8000
# Docs: http://localhost:8000/docs
# Streamlit: http://localhost:8501

# Stop containers
docker-compose down
```

## 📊 Model Training

```bash
# Navigate to source folder
cd src

# Train new model
python train.py

# Output: ../data/model.pkl (updated model)
```

## 🔧 Environment Variables

### Local Development (.env)
```env
API_URL=http://localhost:8000
```

### Streamlit Cloud (Secrets)
```toml
API_URL = "https://house-project-api-docker.onrender.com"
```

### Render (Environment Variables)
```
PORT = 8000  # Auto-configured by Render
```

## 🧪 API Endpoints

### GET /
Health check endpoint
```json
{
  "message": "House Price Prediction API is running"
}
```

### POST /predict
Predict house price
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
  "parking": 2,
  "furnishingstatus": 1
}
```

Response:
```json
{
  "predicted_price": 4500000.0
}
```

## 🚢 Deployment

### Render (Production API)
1. Connected to GitHub repository
2. Auto-deploys after GitHub Actions validation passes
3. Uses root `Dockerfile`
4. Environment: Production

### Streamlit Cloud (Production Frontend)
1. Connected to GitHub repository
2. Main file: `src/app.py`
3. Secret: `API_URL` pointing to Render
4. Auto-deploys on push to main

### GitHub Actions (CI/CD)
- Validates on every push to main
- Checks for required files (src/api.py, data/model.pkl, Dockerfile)
- Installs dependencies and runs tests
- Render waits for validation before deploying

## 📚 Documentation

- [📖 Architecture](docs/ARCHITECTURE.md)
- [🐳 Docker Learning](docs/DOCKER_LEARNING.md)
- [🐳 Docker Local Setup](docs/DOCKER_LOCAL.md)
- [☁️ AWS Lambda](docs/AWS_LAMBDA.md)

## 🔒 Security Notes

- `.env` file is gitignored (contains local configurations)
- Secrets stored in platform-specific secret managers
- Model.pkl (5MB) is tracked in Git for portability
- Virtual environment (`house/`) excluded from Git

## 🤝 Contributing

This is a learning/portfolio project. Feel free to:
- Open issues for bugs or suggestions
- Fork the repository
- Submit pull requests

## 📝 License

This project is for educational and portfolio purposes.

##  Acknowledgments

- Dataset: House price data with 11 features
- Framework: FastAPI for modern Python APIs
- UI: Streamlit for rapid prototyping
- Hosting: Render (Docker) + Streamlit Cloud (Free tiers)
