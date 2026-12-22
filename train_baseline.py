"""Baseline model: logistic regression. Run: python3 train_baseline.py"""
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, precision_recall_curve
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUMERIC = ["hour", "day_of_week", "age", "amt", "amt_to_avg",
            "secs_since_prev", "txn_1h", "txn_24h", "dist_mi"]
CATEGORICAL = ["category"]


def main():
    train = pd.read_parquet("data/features_train.parquet")
    val = pd.read_parquet("data/features_val.parquet")

    prep = ColumnTransformer([
        # fill missing values (first transactions), then put numbers on one scale
        ("num", make_pipeline(SimpleImputer(strategy="median", add_indicator=True),
                            StandardScaler()), NUMERIC),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
    ])
    # "balanced" gives the rare fraud cases more weight
    model = make_pipeline(prep, LogisticRegression(class_weight="balanced", max_iter=1000))
    model.fit(train[NUMERIC + CATEGORICAL], train["is_fraud"])

    scores = model.predict_proba(val[NUMERIC + CATEGORICAL])[:, 1]
    precision, recall, thresholds = precision_recall_curve(val["is_fraud"], scores)
    f1 = 2 * precision * recall / (precision + recall + 1e-12)
    best = f1[:-1].argmax()  # the last point has no threshold

    print(f"PR-AUC:    {average_precision_score(val['is_fraud'], scores):.3f}")
    print(f"Threshold: {thresholds[best]:.3f}")
    print(f"Precision: {precision[best]:.3f}")
    print(f"Recall:    {recall[best]:.3f}")


if __name__ == "__main__":
    main()