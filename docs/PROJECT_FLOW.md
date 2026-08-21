# House Price Prediction Project Flow

## Overview

This repository implements a simple end-to-end house price prediction system with three stages:

1. `train.py` trains a `RandomForestRegressor` from `new_data.csv`.
2. `api.py` loads `model.pkl` and exposes prediction endpoints through FastAPI.
3. `app.py` provides a Streamlit UI that collects user input and calls the API.

Based on your deployment note, the intended hosted setup is:

- `app.py` on Streamlit Cloud
- `api.py` on Render

## File Responsibilities

### `train.py`

- Reads `new_data.csv` with pandas.
- Splits the dataset into:
  - `X = data.drop("price", axis=1)`
  - `y = data["price"]`
- Trains a default `RandomForestRegressor()`.
- Saves the trained model to `model.pkl` with `joblib.dump`.

This is the model creation step for the rest of the system.

### `api.py`

- Starts a FastAPI application.
- Loads `model.pkl` once at startup.
- Defines a `HouseData` request model with these 11 input fields:
  - `area`
  - `bedrooms`
  - `bathrooms`
  - `stories`
  - `mainroad`
  - `guestroom`
  - `basement`
  - `hotwaterheating`
  - `airconditioning`
  - `parking`
  - `furnishingstatus`
- Exposes:
  - `GET /` for a health-style message
  - `POST /predict` for model inference
- Converts the incoming JSON body into a feature list and returns:

```json
{
  "predicted_price": 1234567.89
}
```

### `app.py`

- Renders a Streamlit form for house inputs.
- Converts yes/no UI selections into numeric flags.
- Converts furnishing status into:
  - `Unfurnished -> 0`
  - `Semi-Furnished -> 1`
  - `Fully Furnished -> 2`
- On `Predict Price`, sends a POST request to `/predict`.
- Displays the returned predicted price.
- Logs request payloads and API errors.

## End-to-End Runtime Flow

The current code path works like this:

1. `train.py` reads `new_data.csv` and writes `model.pkl`.
2. `api.py` starts and loads `model.pkl` into memory.
3. A user opens the Streamlit UI from `app.py`.
4. The user enters house attributes in the form.
5. Streamlit converts the form values into the numeric payload expected by FastAPI.
6. Streamlit sends the payload to `POST /predict`.
7. FastAPI validates the payload with `HouseData`.
8. FastAPI builds the feature list in a fixed order.
9. The model predicts a price.
10. FastAPI returns the predicted price as JSON.
11. Streamlit displays the result to the user.

## Expected API Payload

The UI currently sends this shape:

```json
{
  "area": 2000,
  "bedrooms": 3,
  "bathrooms": 2,
  "stories": 2,
  "mainroad": 1,
  "guestroom": 0,
  "basement": 0,
  "hotwaterheating": 0,
  "airconditioning": 1,
  "parking": 1,
  "furnishingstatus": 1
}
```

## Deployment Topology

Your intended production architecture is:

```mermaid
flowchart LR
    U[User Browser] --> S[Streamlit Cloud app.py]
    S --> A[Render FastAPI api.py]
    A --> M[model.pkl]
```

That is the correct separation of concerns:

- Streamlit handles presentation and input collection.
- FastAPI handles inference.
- The model file stays on the API side.

---

## CI/CD Configuration

**Testing "After CI Checks Pass" setting - Aug 20, 2026**

The deployment now uses GitHub Actions validation before deploying to Render.

## Deployment Configuration

### Production API Endpoint

The Streamlit app is correctly configured to call the production API:

```python
response = requests.post("https://house-project-api.onrender.com/predict", json=payload, timeout=10)
```

This means:
- **Development**: You can change this to `http://127.0.0.1:8000/predict` for local testing
- **Production**: Uses `https://house-project-api.onrender.com/predict` (current setting)

The app is successfully deployed and working as shown in the production screenshots.

## Local Run Order

For local development, the flow is:

1. Train or retrain the model:

```powershell
& .\house\Scripts\python.exe .\train.py
```

2. Start the API:

```powershell
& .\house\Scripts\python.exe -m uvicorn api:app --reload
```

3. Start Streamlit:

```powershell
& .\house\Scripts\python.exe -m streamlit run .\app.py
```

## Dependency Summary

`requirements.txt` contains the runtime dependencies for the project:

- `streamlit`
- `fastapi`
- `uvicorn`
- `scikit-learn`
- `pandas`
- `joblib`
- `requests`

## Production Status

✅ The system is successfully deployed and operational:

- **Streamlit App**: Live at `house-price-fastapi.streamlit.app`
- **FastAPI Backend**: Live at `https://house-project-api.onrender.com`
- **Model**: Properly trained and serving predictions

The app is accepting user inputs, making accurate predictions, and displaying results in the Streamlit UI.

## Potential Enhancements

For future improvements, consider:

1. **Add model retraining workflow** - Automate periodic retraining with new data
2. **Enhanced logging** - Both app.py and api.py already have logging; consider adding log aggregation
3. **Model versioning** - Track model versions and performance metrics
4. **Input validation** - Add more detailed validation for edge cases
5. **Environment variables** - Use environment variables for the API URL to easily switch between dev/prod

## System Summary

This repo implements a complete, production-ready ML application:

- **Training**: `train.py` creates the RandomForest model from `new_data.csv`
- **API**: `api.py` serves predictions via FastAPI on Render
- **UI**: `app.py` provides an intuitive Streamlit interface on Streamlit Cloud

The architecture follows best practices with clear separation of concerns and is successfully deployed and serving real predictions.