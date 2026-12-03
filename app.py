"""Flask REST API for customer insights demo."""
from pathlib import Path
import os
import joblib
import numpy as np
from flask import Flask, jsonify, request
from dotenv import load_dotenv
from sentiment import analyze_sentiment

load_dotenv()
BASE = Path(__file__).resolve().parent
MODEL_DIR = BASE / "models"
app = Flask(__name__)

def load_artifacts():
    required = ["segmentation.joblib", "churn_pipeline.joblib", "cltv_pipeline.joblib"]
    missing = [name for name in required if not (MODEL_DIR / name).exists()]
    if missing:
        raise RuntimeError("Model files missing. Run `python train_models.py` first.")
    return (
        joblib.load(MODEL_DIR / required[0]),
        joblib.load(MODEL_DIR / required[1]),
        joblib.load(MODEL_DIR / required[2]),
    )

@app.get("/health")
def health():
    return jsonify({"status": "ok"})

@app.post("/predict")
def predict():
    payload = request.get_json(silent=True) or {}
    fields = ["age", "income", "spending_score", "website_visits", "support_tickets", "total_spend"]
    try:
        values = [float(payload[field]) for field in fields]
        if not 18 <= values[0] <= 100:
            raise ValueError("age must be between 18 and 100")
        if not 0 <= values[2] <= 100:
            raise ValueError("spending_score must be between 0 and 100")
        if any(v < 0 for v in values[1:]):
            raise ValueError("income, visits, tickets, and total_spend cannot be negative")
    except (KeyError, TypeError, ValueError) as exc:
        return jsonify({"error": f"Invalid input: {exc}"}), 400

    try:
        segmentation, churn_model, cltv_model = load_artifacts()
        row = np.array([values], dtype=float)
        scaled = segmentation["scaler"].transform(row)
        segment = int(segmentation["model"].predict(scaled)[0])
        churn = int(churn_model.predict(row)[0])
        churn_probability = float(churn_model.predict_proba(row)[0][1])
        cltv = float(cltv_model.predict(row)[0])
        sentiment = analyze_sentiment(str(payload.get("feedback", "")))
        return jsonify({
            "customer_segment": segment,
            "churn_prediction": "likely_to_churn" if churn else "not_likely_to_churn",
            "churn_probability": round(churn_probability, 4),
            "estimated_cltv": round(max(cltv, 0), 2),
            "sentiment": sentiment,
            "note": "Demo predictions from models trained on synthetic data; not business advice."
        })
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
