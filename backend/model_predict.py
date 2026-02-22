import os
import requests
import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder, MinMaxScaler
import re
import json
from joblib import load

# Load the dataset
data = pd.read_csv('dataset3k.csv')

# Define features and targets
features = ['Product Type', 'Product Description', 'Estimated Budget', 'Product Stage']
targets = ['Modules', 'Module Goals', 'Dependencies', 'Tools and Tech',
           'Feature Recommendations', 'Product Success Rate', 'Cost Efficiency',
           'Testing Guidelines', 'Market Demand', 'Recommendation', 'Market Feedback Rating']

# Encode categorical features and targets
encoders = {col: LabelEncoder() for col in features + targets}
for col in features + targets:
    data[col] = data[col].astype(str).str.strip().str.lower()
    data[col] = encoders[col].fit_transform(data[col])

# Normalize features and targets
scaler_X = MinMaxScaler()
scaler_y = MinMaxScaler()
X = scaler_X.fit_transform(data[features].values)
y = scaler_y.fit_transform(data[targets].values)

# Save scalers and encoders for reuse
import joblib
joblib.dump(scaler_X, 'scaler_X.pkl')
joblib.dump(scaler_y, 'scaler_y.pkl')
joblib.dump(encoders, 'encoders.pkl')

# Load API key securely
API_KEY = os.getenv("GEMINI_API_KEY")
API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={API_KEY}"

def query_gemini_api(prompt):
    headers = {'Content-Type': 'application/json'}
    payload = {
        "contents": [{"parts": [{"text": prompt}]}]
    }
    response = requests.post(API_URL, headers=headers, json=payload)
    if response.status_code == 200:
        return response.json().get("candidates", [{}])[0].get("content", "No response")
    else:
        return f"Error: {response.status_code}, {response.text}"

def parse_ai_response(text):
    """
    Extracts key fields from the AI response and formats them into a neat structure.
    """
    patterns = {
        "Budget": r"\*\*Budget:\*\* ([^\n]+)",
        "Stage": r"\*\*Stage:\*\* ([^\n]+)",
        "Development Steps": r"\*\*I\. Development Steps:\*\*\n(.+?)\n\n",
        "Goals": r"\*\*II\. Goals:\*\*\n(.+?)\n\n",
        "Dependencies": r"\*\*III\. Dependencies:\*\*\n(.+?)\n\n",
        "Tools": r"\*\*IV\. Tools:\*\*\n(.+?)\n\n",
        "Recommendations": r"\*\*V\. Recommendations:\*\*\n(.+?)\n\n",
        "Budget Allocation": r"\*\*VI\. Budget Allocation.*?:\*\*\n(.+?)\n\n",
    }
    structured_output = {}
    for field, pattern in patterns.items():
        match = re.search(pattern, text, re.DOTALL)
        if match:
            structured_output[field] = match.group(1).strip()
    return structured_output

def generate_predictions(product_type, product_description, estimated_budget, product_stage):
    # Prompt for API request
    prompt = (
        f"Predict development steps, goals, dependencies, tools, and recommendations for a {product_type} product.\n"
        f"Description: {product_description}\nBudget: {estimated_budget}\nStage: {product_stage}."
    )

    # Query API and get response
    response = query_gemini_api(prompt)

    # Extract content safely from the response dictionary
    content = response.get("parts", [{}])[0].get("text", "")

    # Parse and display the response
    parsed_response = parse_ai_response(content)

    return parsed_response