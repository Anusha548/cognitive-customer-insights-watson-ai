# Cognitive Customer Insights with Watson AI

A reproducible learning/demo implementation based on the workflow and code examples in the Rooman Technologies internship report.

## What it demonstrates
- Customer data preparation and feature scaling
- Customer segmentation with K-Means (and optional DBSCAN exploration)
- Churn classification with Logistic Regression
- Customer Lifetime Value (CLTV) estimation with Linear Regression
- Customer feedback sentiment analysis (IBM Watson NLU when configured; simple local demo fallback otherwise)
- Flask REST API and Streamlit interface

> **Important:** The internship report describes the project design, sample snippets, candidate algorithms, and possible deployment approach. It does not provide a complete, verified production codebase, dataset, trained model files, or confirmed cloud deployment. This repository is a reconstructed, runnable educational implementation based on those descriptions. It uses generated demo data, not company/customer data. Do not describe it as the original source code or a production deployment.

## Project structure
```text
.
├── app.py                 # Flask API
├── train_models.py       # Creates demo data, trains models, saves artifacts
├── streamlit_app.py      # Interactive UI calling Flask API
├── sentiment.py          # Optional IBM Watson NLU integration
├── requirements.txt
├── .env.example
├── data/
│   └── customers_demo.csv  # Generated on first training run
└── models/                 # Model artifacts generated on first training run
```

## Setup
Python 3.10+ recommended.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
python train_models.py
```

The training script generates a synthetic customer dataset in `data/customers_demo.csv`, trains the models, prints evaluation metrics, and writes model artifacts into `models/`.

## Run the API
```bash
python app.py
```
API runs at `http://127.0.0.1:5000`.

Example request:
```bash
curl -X POST http://127.0.0.1:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"age": 30, "income": 50000, "spending_score": 65, "website_visits": 12, "support_tickets": 1, "total_spend": 12000, "feedback": "I love the service"}'
```

## Run the Streamlit interface
Keep Flask running in one terminal, then run:
```bash
streamlit run streamlit_app.py
```

## Optional IBM Watson Natural Language Understanding
The report includes IBM Watson NLU sentiment-analysis examples. To use the live service:
1. Copy `.env.example` to `.env`.
2. Add your IBM Watson NLU API key and service URL.
3. Install dependencies (already listed in requirements).
4. Restart the Flask API.

Never commit `.env` or API credentials. If credentials are not configured, the API uses a small local keyword-based fallback for demonstration only; it is not a substitute for Watson NLU.

## API
`POST /predict` accepts:
- `age` (18–100)
- `income` (numeric)
- `spending_score` (0–100)
- `website_visits` (non-negative integer)
- `support_tickets` (non-negative integer)
- `total_spend` (numeric)
- `feedback` (optional text)

Returns customer segment, churn prediction, estimated CLTV, and sentiment result.

## Limitations
- Synthetic data is used so the project runs without private customer records.
- Demo model metrics are not evidence of business performance.
- The report lists additional algorithms (DBSCAN, Decision Tree, Random Forest, SVM, SVR, collaborative/content-based recommendations, RNNs) as possible approaches. This compact implementation uses a subset to provide an end-to-end working example.
- Cloud deployment is not included.
