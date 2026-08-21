# train_model.py

import pandas as pd
import joblib
from sklearn.ensemble import RandomForestRegressor
import os

# Get project root directory (parent of src/)
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Load dataset
data = pd.read_csv(os.path.join(project_root, "data", "new_data.csv"))

# Features & target
X = data.drop("price", axis=1)
y = data["price"]

# Train model
model = RandomForestRegressor()
model.fit(X, y)

# Save model
joblib.dump(model, os.path.join(project_root, "data", "model.pkl"))

print("Model trained and saved as data/model.pkl")
