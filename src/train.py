# train_model.py

import pandas as pd
import joblib
from sklearn.ensemble import RandomForestRegressor

# Load dataset
data = pd.read_csv("../data/new_data.csv")

# Features & target
X = data.drop("price", axis=1)
y = data["price"]

# Train model
model = RandomForestRegressor()
model.fit(X, y)

# Save model
joblib.dump(model, "../data/model.pkl")

print("Model trained and saved as model.pkl")
