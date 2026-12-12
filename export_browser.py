"""Check browser assets against a freshly trained, trusted local model."""

import argparse
import json
import random
import joblib
from schema import ROOT, MODEL
from train_models import make_demo_data


def sample():
    df = make_demo_data(1000, seed=5419).drop(columns=["churn", "cltv"])
    df.insert(0, "customer_id", [f"DEMO-{i+1:04}" for i in range(len(df))])
    r = random.Random(89)
    df["feedback"] = [
        r.choice(
            [
                "The support team was excellent.",
                "Very helpful staff!",
                "Great product, but terrible shipping.",
                "I placed my order yesterday.",
                "The service was awful.",
                "I love this product.",
                "",
                "Delivery was late and I am disappointed.",
                "The experience was not good.",
                "My order arrived on Tuesday.",
            ]
        )
        for _ in range(len(df))
    ]
    return df.to_csv(index=False, lineterminator="\n")


def scaler(s):
    return dict(mean=s.mean_.tolist(), scale=s.scale_.tolist())


def linear(m):
    return dict(weights=m.coef_.flatten().tolist(), bias=float(m.intercept_.item()))


def parameters():
    b = joblib.load(MODEL)
    s, k = b["segment"]
    a, l = b["cltv"]
    t, r = b["churn"]
    ev = json.loads((ROOT / "evaluation.json").read_text(encoding="utf-8"))
    return dict(
        seg=scaler(s),
        centers=k.cluster_centers_.tolist(),
        cltv={**scaler(a), **linear(l)},
        review={**scaler(t.named_transformers_["behavior"]), **linear(r)},
        threshold=b["threshold"],
        groups=ev["profiles"],
        evaluation=ev["churn"],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--write", action="store_true", help="Replace docs/model.js and docs/demo.js"
    )
    args = parser.parse_args()
    changed = []
    for filename, key, data in [
        ("model.js", "M", parameters()),
        ("demo.js", "demoCSV", sample()),
    ]:
        target = ROOT / "docs" / filename
        output = (
            "const " + key + "=" + json.dumps(data, allow_nan=False) + ";"
        ).encode()
        if args.write:
            target.write_bytes(output)
        elif not target.exists() or target.read_bytes() != output:
            changed.append(filename)
    if changed:
        raise SystemExit("Browser assets differ: " + ", ".join(changed))
    print("Browser assets written." if args.write else "Browser assets match.")


if __name__ == "__main__":
    main()
