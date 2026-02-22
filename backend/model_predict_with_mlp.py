import os
import requests
import numpy as np
import pandas as pd
import re
import json
from joblib import load
from sklearn.preprocessing import LabelEncoder, MinMaxScaler

# Load pre-trained model and preprocessing tools
mlp_model = load('trained_model.pkl')  # Load trained model
scaler_X = load('scaler_X.pkl')
scaler_y = load('scaler_y.pkl')
encoders = load('encoders.pkl')

# Define features and targets
features = ['Product Type', 'Product Description', 'Estimated Budget', 'Product Stage']
targets = ['Modules', 'Module Goals', 'Dependencies', 'Tools and Tech',
           'Feature Recommendations', 'Product Success Rate', 'Cost Efficiency',
           'Testing Guidelines', 'Market Demand', 'Recommendation', 'Market Feedback Rating']

# Load API key for Gemini (ONLY FOR TEXT REFINEMENT)
API_KEY = os.getenv("GEMINI_API_KEY")
API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={API_KEY}"

def query_gemini_api(prompt):
    """Refines structured data into readable text using Gemini API (ONLY for formatting)."""
    headers = {'Content-Type': 'application/json'}
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    
    response = requests.post(API_URL, headers=headers, json=payload)
    if response.status_code == 200:
        return response.json().get("candidates", [{}])[0].get("content", "No response")
    else:
        return f"Error: {response.status_code}, {response.text}"

def generate_predictions(product_type, product_description, estimated_budget, product_stage):
    """
    Generates product development predictions using trained model.
    """

    # Convert input data to lower-case and strip spaces
    input_data = [str(val).strip().lower() for val in [product_type, product_description, estimated_budget, product_stage]]

    # Encode categorical inputs using the trained encoders
    encoded_input = [encoders[col].transform([input_data[i]])[0] for i, col in enumerate(features)]

    # Normalize input using the trained scaler
    normalized_input = scaler_X.transform([encoded_input])

    # Predict using trained model
    predictions = mlp_model.predict(normalized_input)

    # Reverse transform predictions (denormalization)
    predictions = scaler_y.inverse_transform(predictions)

    # Convert numerical predictions back to readable text
    decoded_predictions = {target: encoders[target].inverse_transform([int(round(val))])[0] for target, val in zip(targets, predictions[0])}

    return decoded_predictions

def refine_with_gemini(predictions):
    """
    Uses Gemini to refine structured output into readable text (NOT for generating predictions).
    """
    prompt = f"Format the following structured product development data into a clear, readable guide:\n{json.dumps(predictions, indent=2)}"
    
    response = query_gemini_api(prompt)
    return response if "Error" not in response else predictions  # Return Gemini response or fallback to structured data

