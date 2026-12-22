"""VEYRITH feature engineering. Run from the project folder: python3 feature_engineer.py"""
import numpy as np
import pandas as pd

TIME = "trans_date_trans_time"
FEATURES = ["hour", "day_of_week", "age", "category", "amt", "amt_to_avg",
            "secs_since_prev", "txn_1h", "txn_24h", "dist_mi"]


def haversine(lat1, lon1, lat2, lon2):
    """Distance in miles between two points (works on whole columns)."""
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = (np.sin((lat2 - lat1) / 2) ** 2
         + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2)
    return 2 * 3958.8 * np.arcsin(np.sqrt(a))


def add_features(raw):
    df = raw.copy()
    df[TIME] = pd.to_datetime(df[TIME])
    df = df.sort_values(["cc_num", TIME], kind="stable")

    df["hour"] = df[TIME].dt.hour
    df["day_of_week"] = df[TIME].dt.day_of_week
    df["age"] = (df[TIME] - pd.to_datetime(df["dob"])).dt.days // 365.25
    df["dist_mi"] = haversine(df["lat"], df["long"], df["merch_lat"], df["merch_long"])

    card = df.groupby("cc_num")
    n_past = card.cumcount()                      # 0 for a card's first transaction
    past_sum = card["amt"].cumsum() - df["amt"]   # excludes the current amount
    df["amt_to_avg"] = df["amt"] / (past_sum / n_past.where(n_past > 0))
    df["secs_since_prev"] = card[TIME].diff().dt.total_seconds()

    for name, window in [("txn_1h", "1h"), ("txn_24h", "24h")]:
        # closed="left" means: include the past, exclude the current moment
        counts = card.rolling(window, on=TIME, closed="left")["amt"].count()
        df[name] = counts.fillna(0).to_numpy().astype(int)
    return df


def check_leakage(raw, full):
    """Delete the latest 10% of rows. Features of earlier rows must not change."""
    times = pd.to_datetime(raw[TIME])
    part = add_features(raw[times < times.quantile(0.9)])
    pd.testing.assert_frame_equal(part[FEATURES], full.loc[part.index, FEATURES])
    print("Leakage test: PASS")


def main():
    raw = pd.read_csv("data/fraudTrain.csv", index_col=0)
    print(f"Loaded {len(raw):,} rows", flush=True)

    df = add_features(raw)
    print("Features built", flush=True)
    check_leakage(raw, df)

    sample = df[df["cc_num"] == 2703186189652095].head(4)
    print(sample[[TIME, "secs_since_prev", "txn_1h", "txn_24h", "amt_to_avg"]].to_string(index=False))

    cutoff = df[TIME].quantile(0.8)
    train, val = df[df[TIME] < cutoff], df[df[TIME] >= cutoff]
    assert train[TIME].max() < val[TIME].min()
    for name, part in [("train", train), ("val", val)]:
        part[FEATURES + ["is_fraud", TIME]].to_parquet(f"data/features_{name}.parquet")
        print(f"{name}: {len(part):,} rows, fraud rate {part['is_fraud'].mean():.2%}")


if __name__ == "__main__":
    main()