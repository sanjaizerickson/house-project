# streamlit_app.py (with logging)

import streamlit as st
import requests
import logging # 1. Import the logging library
import json     # Import json to pretty-print the payload
import os       # Import os for environment variables
from dotenv import load_dotenv  # Import dotenv to load .env file

# Load environment variables from .env file
load_dotenv()

# 2. Configure basic logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - Streamlit - %(levelname)s - %(message)s'
)

st.title("🏠 House Price Prediction")
st.write("Enter the details of the house to get a price prediction.")

# --- UI Inputs ---
col1, col2 = st.columns(2)
with col1:
    # ... (all your st.number_input fields are perfect, no changes needed)
    area = st.number_input("Area (sq ft)", min_value=100, value=2000, step=50)
    bedrooms = st.number_input("Bedrooms", min_value=1, max_value=10, value=3, step=1)
    bathrooms = st.number_input("Bathrooms", min_value=1, max_value=8, value=2, step=1)
    stories = st.number_input("Stories", min_value=1, max_value=5, value=2, step=1)
    parking = st.number_input("Parking Spaces", min_value=0, max_value=5, value=1, step=1)

with col2:
    # ... (all your st.selectbox fields are perfect, no changes needed)
    mainroad_selection = st.selectbox("Main Road Access", ["Yes", "No"])
    guestroom_selection = st.selectbox("Guest Room", ["Yes", "No"])
    basement_selection = st.selectbox("Basement", ["Yes", "No"])
    hotwater_selection = st.selectbox("Hot Water Heating", ["Yes", "No"])
    ac_selection = st.selectbox("Air Conditioning", ["Yes", "No"])
    furnishing_selection = st.selectbox(
        "Furnishing Status",
        ["Unfurnished", "Semi-Furnished", "Fully Furnished"]
    )

# --- Data Conversion ---
# (This section is perfect, no changes needed)
mainroad = 1 if mainroad_selection == "Yes" else 0
guestroom = 1 if guestroom_selection == "Yes" else 0
basement = 1 if basement_selection == "Yes" else 0
hotwaterheating = 1 if hotwater_selection == "Yes" else 0
airconditioning = 1 if ac_selection == "Yes" else 0
furnish_map = {
    "Unfurnished": 0, "Semi-Furnished": 1, "Fully Furnished": 2
}
furnishingstatus = furnish_map[furnishing_selection]


# --- API Call on Button Click ---
if st.button("Predict Price"):
    payload = {
        "area": area, "bedrooms": bedrooms, "bathrooms": bathrooms, "stories": stories,
        "mainroad": mainroad, "guestroom": guestroom, "basement": basement,
        "hotwaterheating": hotwaterheating, "airconditioning": airconditioning,
        "parking": parking, "furnishingstatus": furnishingstatus,
    }

    # 3. Log the payload you are about to send
    # Using json.dumps makes the log easier to read
    logging.info(f"Sending request to API. Payload:\n{json.dumps(payload, indent=2)}")

    # Get API URL from environment variable (required - no hardcoded fallback)
    API_URL = os.getenv("API_URL")
    
    if not API_URL:
        st.error("⚠️ API_URL not configured. Please set it in .env (local) or Secrets (Streamlit Cloud).")
        logging.error("API_URL environment variable is not set")
        st.stop()
    
    logging.info(f"Using API endpoint: {API_URL}")
    
    try:
        response = requests.post(f"{API_URL}/predict", json=payload, timeout=10)
        response.raise_for_status()

        prediction = response.json()["predicted_price"]

        # 4. Log the successful result
        logging.info(f"Received successful response. Prediction: {prediction:,.2f}")
        st.success(f"### Predicted House Price:  ₹{prediction:,.2f}")

    # 5. Log any errors that occur
    except requests.exceptions.HTTPError as err:
        logging.error(f"HTTP Error received: {err}")
        if err.response.status_code == 422:
            st.error("Data validation error from API. Please check your inputs.")
            logging.warning(f"API returned 422. Validation details: {err.response.text}")
        else:
            st.error(f"An HTTP error occurred: {err}")

    except requests.exceptions.RequestException as e:
        logging.critical(f"Could not connect to API: {e}")
        st.error(f"Could not connect to the prediction API. Is the server running? Error: {e}")

    except KeyError:
        logging.error("API response was missing the 'predicted_price' key.")
        st.error("The API returned an unexpected response. Please check the API server logs.")
