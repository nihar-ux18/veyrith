"""Main model: XGBoost. Run: python3 train_xgboost.py"""
import joblib
import pandas as pd
from sklearn.metrics import average_precision_score, precision_recall_curve
from xgboost import XGBClassifier

FEATURES = ["hour", "day_of_week", "age", "category", "amt", "amt_to_avg",
            "secs_since_prev", "txn_1h", "txn_24h", "dist_mi"]


def main():
    train = pd.read_parquet("data/features_train.parquet")
    val = pd.read_parquet("data/features_val.parquet")

    # XGBoost handles missing values and categories itself
    categories = pd.CategoricalDtype(sorted(train["category"].unique()))
    for df in (train, val):
        df["category"] = df["category"].astype(categories)

    model = XGBClassifier(n_estimators=400, max_depth=6, learning_rate=0.1,
                          subsample=0.8, colsample_bytree=0.8,
                          enable_categorical=True, eval_metric="aucpr",
                          random_state=42)
    model.fit(train[FEATURES], train["is_fraud"])

    scores = model.predict_proba(val[FEATURES])[:, 1]
    precision, recall, thresholds = precision_recall_curve(val["is_fraud"], scores)
    f1 = 2 * precision * recall / (precision + recall + 1e-12)
    best = f1[:-1].argmax()

    print(f"PR-AUC:    {average_precision_score(val['is_fraud'], scores):.3f}")
    print(f"Threshold: {thresholds[best]:.3f}")
    print(f"Precision: {precision[best]:.3f}")
    print(f"Recall:    {recall[best]:.3f}")

    # saved for SHAP and the dashboard (data/ is not committed)
    joblib.dump({"model": model, "features": FEATURES, "categories": categories,
                 "threshold": float(thresholds[best])}, "data/model.joblib")
    print("Model saved to data/model.joblib")


if __name__ == "__main__":
    main()