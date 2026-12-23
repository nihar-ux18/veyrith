"""Final evaluation on unseen data. Run once: python3 final_test.py"""
import joblib
import pandas as pd
from sklearn.metrics import average_precision_score, precision_score, recall_score
from feature_engineer import TIME, add_features


def main():
    train = pd.read_csv("data/fraudTrain.csv", index_col=0)
    test = pd.read_csv("data/fraudTest.csv", index_col=0)
    # test comes later in time, so each card keeps its earlier history
    both = pd.concat([train.assign(is_test=False), test.assign(is_test=True)],
                     ignore_index=True)
    df = add_features(both)
    df = df[df["is_test"]]
    assert df[TIME].min() >= pd.to_datetime(train[TIME]).max()

    bundle = joblib.load("data/model.joblib")  # model and threshold stay fixed
    X = df[bundle["features"]].copy()
    X["category"] = X["category"].astype(bundle["categories"])
    scores = bundle["model"].predict_proba(X)[:, 1]
    flagged = scores >= bundle["threshold"]

    print(f"Test rows: {len(df):,}, fraud rate {df['is_fraud'].mean():.2%}")
    print(f"PR-AUC:    {average_precision_score(df['is_fraud'], scores):.3f}")
    print(f"Precision: {precision_score(df['is_fraud'], flagged):.3f}")
    print(f"Recall:    {recall_score(df['is_fraud'], flagged):.3f}")


if __name__ == "__main__":
    main()