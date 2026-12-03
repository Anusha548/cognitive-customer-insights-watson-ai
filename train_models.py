"""Generate demo customer data and train segmentation, churn, and CLTV models."""
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans, DBSCAN
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.metrics import accuracy_score, f1_score, mean_squared_error, r2_score, silhouette_score
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

BASE = Path(__file__).resolve().parent
DATA_DIR, MODEL_DIR = BASE / "data", BASE / "models"
DATA_DIR.mkdir(exist_ok=True)
MODEL_DIR.mkdir(exist_ok=True)

FEATURES = ["age", "income", "spending_score", "website_visits", "support_tickets", "total_spend"]

def make_demo_data(n=600, seed=42):
    rng = np.random.default_rng(seed)
    age = rng.integers(18, 71, n)
    income = rng.normal(55000, 18000, n).clip(12000, 150000)
    spending = rng.integers(1, 101, n)
    visits = rng.poisson(8, n)
    tickets = rng.poisson(1.2, n)
    total_spend = (income * spending / 100 * rng.uniform(0.08, 0.35, n)).clip(100, 50000)
    churn_probability = 1 / (1 + np.exp(-(-1.8 + 0.22*tickets - 0.035*visits - 0.012*spending)))
    churn = rng.binomial(1, churn_probability)
    cltv = (total_spend * rng.uniform(1.2, 2.8, n) + income * 0.04 + visits * 80 - tickets * 120).clip(100, None)
    return pd.DataFrame({
        "age": age, "income": income.round(2), "spending_score": spending,
        "website_visits": visits, "support_tickets": tickets,
        "total_spend": total_spend.round(2), "churn": churn, "cltv": cltv.round(2)
    })

def main():
    df = make_demo_data()
    df.to_csv(DATA_DIR / "customers_demo.csv", index=False)
    X = df[FEATURES]
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
    segment_labels = kmeans.fit_predict(X_scaled)
    sil = silhouette_score(X_scaled, segment_labels)
    # DBSCAN is included as an optional comparison; cluster -1 denotes noise.
    dbscan = DBSCAN(eps=1.1, min_samples=5).fit(X_scaled)

    X_train, X_test, y_train, y_test = train_test_split(
        X, df["churn"], test_size=0.2, random_state=42, stratify=df["churn"]
    )
    churn_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("model", LogisticRegression(max_iter=1000, random_state=42))
    ])
    churn_pipeline.fit(X_train, y_train)
    churn_pred = churn_pipeline.predict(X_test)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(churn_pipeline, X, df["churn"], cv=cv, scoring="f1")

    cltv_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("model", LinearRegression())
    ])
    Xr_train, Xr_test, yr_train, yr_test = train_test_split(
        X, df["cltv"], test_size=0.2, random_state=42
    )
    cltv_pipeline.fit(Xr_train, yr_train)
    cltv_pred = cltv_pipeline.predict(Xr_test)

    joblib.dump({"scaler": scaler, "model": kmeans}, MODEL_DIR / "segmentation.joblib")
    joblib.dump(churn_pipeline, MODEL_DIR / "churn_pipeline.joblib")
    joblib.dump(cltv_pipeline, MODEL_DIR / "cltv_pipeline.joblib")

    print("Training complete using SYNTHETIC demo data.")
    print(f"K-Means silhouette score: {sil:.3f}")
    print(f"DBSCAN clusters (excluding noise): {len(set(dbscan.labels_)) - (1 if -1 in dbscan.labels_ else 0)}")
    print(f"Churn accuracy: {accuracy_score(y_test, churn_pred):.3f}")
    print(f"Churn F1: {f1_score(y_test, churn_pred, zero_division=0):.3f}")
    print(f"Mean 5-fold churn F1: {cv_scores.mean():.3f}")
    print(f"CLTV RMSE: {mean_squared_error(yr_test, cltv_pred) ** 0.5:.2f}")
    print(f"CLTV R2: {r2_score(yr_test, cltv_pred):.3f}")
    print(f"Saved model files to: {MODEL_DIR}")

if __name__ == "__main__":
    main()
