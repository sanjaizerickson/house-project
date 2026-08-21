# api.py (with logging)

from fastapi import FastAPI
from pydantic import BaseModel
import joblib
import logging
import os

# Configure basic logging to show time, level, and message
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - API - %(levelname)s - %(message)s'
)

app = FastAPI()

# Load trained model
# Get project root directory (parent of src/) for robust path resolution
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
model_path = os.path.join(project_root, "data", "model.pkl")
model = joblib.load(model_path)
logging.info(f"Model loaded from: {model_path}")

class HouseData(BaseModel):
    area: int
    bedrooms: int
    bathrooms: int
    stories: int
    mainroad: int
    guestroom: int
    basement: int
    hotwaterheating: int
    airconditioning: int
    parking: int
    furnishingstatus: int

@app.get("/")
def home():
    return {"message": "House Price Prediction API is running"}

@app.post("/predict")
def predict(data: HouseData):
    # 3. Log the data as soon as it's received and validated
    logging.info(f"Received prediction request. Data: {data.dict()}")

    features = [[
        data.area, data.bedrooms, data.bathrooms, data.stories, data.mainroad,
        data.guestroom, data.basement, data.hotwaterheating, data.airconditioning,
        data.parking, data.furnishingstatus
    ]]
    logging.info(f"Features prepared for model: {features}")

    prediction = model.predict(features)
    predicted_price = float(prediction[0]) # Convert to standard Python float

    # 4. Log the final result before sending it back
    logging.info(f"Sending prediction: {predicted_price:,.2f}")

    return {"predicted_price": predicted_price}
