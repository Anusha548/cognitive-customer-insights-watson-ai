from pathlib import Path
import math
import pandas as pd

ROOT = Path(__file__).resolve().parent
MODEL = ROOT / "models" / "demo.joblib"
FEATURES = [
    "age",
    "income",
    "spending_score",
    "website_visits",
    "support_tickets",
    "total_spend",
]
LIMITS = [(18, 100), (0, 1e9), (0, 100), (0, 1e6), (0, 1e6), (0, 1e9)]


def parse(body):
    if not isinstance(body, dict) or set(body) - set(FEATURES + ["feedback"]):
        raise ValueError("Expected a customer object with only documented fields.")
    for key, (low, high) in zip(FEATURES, LIMITS):
        v = body.get(key)
        if type(v) not in (int, float) or not low <= v <= high or not math.isfinite(v):
            raise ValueError(f"{key} must be a number between {low:g} and {high:g}.")
        if key in ("age", "website_visits", "support_tickets") and int(v) != v:
            raise ValueError(f"{key} must be a whole number.")
    text = body.get("feedback", "")
    if not isinstance(text, str) or len(text) > 2000:
        raise ValueError("Feedback must be text of at most 2000 characters.")
    return pd.DataFrame([[body[k] for k in FEATURES]], columns=FEATURES), text
