"""Rebuild the demo and write evidence from a deterministic evaluation."""

import json
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.cluster import KMeans, DBSCAN
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    average_precision_score,
    confusion_matrix,
    silhouette_score,
    adjusted_rand_score,
    mean_squared_error,
    r2_score,
)
from schema import FEATURES, ROOT, MODEL


def make_demo_data(n=600, seed=42):
    rng = np.random.default_rng(seed)
    age = rng.integers(18, 71, n)
    income = rng.normal(55000, 18000, n).clip(12000, 150000)
    spending = rng.integers(1, 101, n)
    visits = rng.poisson(8, n)
    tickets = rng.poisson(1.2, n)
    total_spend = (income * spending / 100 * rng.uniform(0.08, 0.35, n)).clip(
        100, 50000
    )
    churn_probability = 1 / (
        1 + np.exp(-(-1.8 + 0.22 * tickets - 0.035 * visits - 0.012 * spending))
    )
    churn = rng.binomial(1, churn_probability)
    cltv = (
        total_spend * rng.uniform(1.2, 2.8, n)
        + income * 0.04
        + visits * 80
        - tickets * 120
    ).clip(100, None)
    return pd.DataFrame(
        {
            "age": age,
            "income": income.round(2),
            "spending_score": spending,
            "website_visits": visits,
            "support_tickets": tickets,
            "total_spend": total_spend.round(2),
            "churn": churn,
            "cltv": cltv.round(2),
        }
    )


def scores(y, p, threshold):
    pred = p >= threshold
    return dict(
        accuracy=accuracy_score(y, pred),
        precision=precision_score(y, pred, zero_division=0),
        recall=recall_score(y, pred),
        f1=f1_score(y, pred, zero_division=0),
        average_precision=average_precision_score(y, p),
        matrix=confusion_matrix(y, pred, labels=[0, 1]).tolist(),
    )


def classifier(weight):
    return make_pipeline(
        StandardScaler(), LogisticRegression(class_weight=weight, max_iter=1000)
    )


def regression(y, p):
    return dict(rmse=float(np.sqrt(mean_squared_error(y, p))), r2=r2_score(y, p))


def main():
    df = make_demo_data()
    MODEL.parent.mkdir(exist_ok=True)
    (ROOT / "data").mkdir(exist_ok=True)
    df.to_csv(ROOT / "data/customers_demo.csv", index=False)
    train, test = train_test_split(
        df, test_size=0.2, random_state=42, stratify=df.churn
    )
    x, y = train[FEATURES], train.churn
    folds = StratifiedKFold(5, shuffle=True, random_state=42)
    # These columns are specified by the simulator. Never train on churn or CLTV.
    model = make_pipeline(
        ColumnTransformer(
            [
                (
                    "behavior",
                    StandardScaler(),
                    ["support_tickets", "website_visits", "spending_score"],
                )
            ]
        ),
        LogisticRegression(alpha=10.0, max_iter=1000),
    )
    oof = cross_val_predict(model, x, y, cv=folds, method="predict_proba")[:, 1]
    cutoff = float(np.quantile(oof, 0.90))
    best = dict(threshold=cutoff, **scores(y, oof, cutoff))
    model.fit(x, y)
    original = classifier(None).fit(x, y)
    v1 = classifier("balanced").fit(x, y)
    report = dict(selection=best, churn={})
    for name, sample in [
        ("reviewed_split", test),
        ("prior_simulation", make_demo_data(600, 2026)),
        (
            "new_simulations",
            pd.concat(
                [make_demo_data(600, s) for s in range(3000, 3020)], ignore_index=True
            ),
        ),
    ]:
        a, b = sample[FEATURES], sample.churn
        report["churn"][name] = dict(
            majority=scores(b, np.zeros(len(b)), 0.5),
            original=scores(b, original.predict_proba(a)[:, 1], 0.5),
            previous=scores(b, v1.predict_proba(a)[:, 1], 0.05),
            selected=scores(b, model.predict_proba(a)[:, 1], cutoff),
            prevalence=float(b.mean()),
        )
    # Keep the original regression split independent of churn selection.
    a, b = train_test_split(df, test_size=0.2, random_state=42)
    reg = make_pipeline(StandardScaler(), LinearRegression()).fit(a[FEATURES], a.cltv)
    report["cltv"] = dict(
        mean=regression(b.cltv, np.repeat(a.cltv.mean(), len(b))),
        served=regression(b.cltv, reg.predict(b[FEATURES]).clip(0)),
    )
    scaler = StandardScaler().fit(df[FEATURES])
    z = scaler.transform(df[FEATURES])
    report["clusters"] = {}
    for k in range(2, 6):
        fits = [
            KMeans(n_clusters=k, n_init=10, random_state=s).fit(z) for s in (42, 7, 19)
        ]
        labels = fits[0].labels_
        report["clusters"][k] = dict(
            silhouettes=[silhouette_score(z, m.labels_) for m in fits],
            agreement_with_42=[
                adjusted_rand_score(labels, m.labels_) for m in fits[1:]
            ],
        )
        if k == 3:
            segment = fits[0]
            groups = df[FEATURES].groupby(labels)
            report["profiles"] = (
                groups.median().assign(size=groups.size()).to_dict("index")
            )
    report["dbscan_clusters"] = len(set(DBSCAN(eps=1.1).fit_predict(z)) - {-1})
    joblib.dump(
        dict(
            features=FEATURES,
            segment=make_pipeline(scaler, segment),
            churn=model,
            version=2,
            threshold=best["threshold"],
            cltv=reg,
        ),
        MODEL,
    )
    (ROOT / "evaluation.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )
    print(report["selection"], report["churn"]["reviewed_split"]["selected"])


if __name__ == "__main__":
    main()
