"""Explain flagged transactions with SHAP values. Run: python3 explain.py"""
import joblib
import pandas as pd
from xgboost import DMatrix


def reason(name, row):
    """Turn a feature and its value into a plain sentence."""
    v = row[name]
    if pd.isna(v):
        return f"No earlier history for {name}"
    text = {
        "amt": lambda: f"Transaction amount is ${v:,.2f}",
        "amt_to_avg": lambda: f"Amount is {v:.1f}x this card's past average",
        "hour": lambda: f"Transaction made at {int(v):02d}:00 hours",
        "category": lambda: f"Merchant category is {v}",
        "txn_1h": lambda: f"{int(v)} earlier transactions in the past hour",
        "txn_24h": lambda: f"{int(v)} earlier transactions in the past 24 hours",
        "secs_since_prev": lambda: f"{v / 60:,.0f} minutes since the previous transaction",
        "age": lambda: f"Customer age is {int(v)}",
        "dist_mi": lambda: f"Merchant is {v:.0f} miles from the customer",
        "day_of_week": lambda: "Transaction made on " + ["Monday", "Tuesday", "Wednesday", "Thursday",
                                                        "Friday", "Saturday", "Sunday"][int(v)],
    }
    return text[name]()


def score(rows, bundle):
    """Return score, risk level, action and top reasons for each row."""
    X = rows[bundle["features"]].copy()
    X["category"] = X["category"].astype(bundle["categories"])
    probs = bundle["model"].predict_proba(X)[:, 1]
    # XGBoost's built-in SHAP values (the last column is the base value)
    shap_values = bundle["model"].get_booster().predict(
        DMatrix(X, enable_categorical=True), pred_contribs=True)[:, :-1]

    results = []
    for i, prob in enumerate(probs):
        if prob >= bundle["threshold"]:
            level, action = "High", "Block and review"
        elif prob >= 0.10:  # our own choice for the middle band
            level, action = "Medium", "Verify with customer"
        else:
            level, action = "Low", "Approve"
        # keep the 3 features that pushed the score UP the most
        top = sorted(zip(shap_values[i], bundle["features"]), reverse=True)[:3]
        reasons = [reason(f, X.iloc[i]) for s, f in top if s > 0]
        results.append({"score": float(prob), "level": level,
                        "action": action, "reasons": reasons})
    return results


def main():
    bundle = joblib.load("data/model.joblib")
    val = pd.read_parquet("data/features_val.parquet")
    frauds = val[val["is_fraud"] == 1].head(3)
    for r in score(frauds, bundle):
        print(f"\nScore {r['score']:.3f} | {r['level']} | {r['action']}")
        for line in r["reasons"]:
            print("  -", line)


if __name__ == "__main__":
    main()