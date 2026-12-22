#!/usr/bin/env python3
"""Exploration script for fraudTrain.csv only.

Outputs:
- Shape (rows, columns)
- Column types (dtype per column)
- Missing values count and percentage per column
- Fraud rate (percentage of transactions flagged as fraud)
- Date range (min / max transaction date)
- Fraud by category (count and rate per category)
- Fraud by hour of day
- Fraud by amount (stats for fraud vs non-fraud)

Designed to run on fraudTrain.csv only — no data leakage, no test data touched.
"""

import sys
import pandas as pd

DATA_PATH = "data/fraudTrain.csv"


def load(path: str) -> pd.DataFrame:
    return pd.read_csv(path)


def shape_info(df: pd.DataFrame) -> None:
    print("=== SHAPE ===")
    print(f"Rows: {len(df):,}")
    print(f"Columns: {df.shape[1]}")
    print()


def column_types(df: pd.DataFrame) -> None:
    print("=== COLUMN TYPES ===")
    for col in df.columns:
        print(f"  {col}: {df[col].dtype}")
    print()


def missing_values(df: pd.DataFrame) -> None:
    print("=== MISSING VALUES ===")
    missing = df.isnull().sum()
    pct = (missing / len(df) * 100).round(2)
    for col in df.columns:
        m = missing[col]
        print(f"  {col}: {m:,} missing ({pct[col]}%)")
    print()


def fraud_rate(df: pd.DataFrame) -> None:
    print("=== FRAUD RATE ===")
    frauds = int(df["is_fraud"].sum())
    total = len(df)
    rate = frauds / total * 100
    print(f"Fraud transactions: {frauds:,}")
    print(f"Total transactions: {total:,}")
    print(f"Fraud rate: {rate:.2f}%")
    print()


def date_range(df: pd.DataFrame) -> None:
    print("=== DATE RANGE ===")
    df["trans_date_trans_time"] = pd.to_datetime(df["trans_date_trans_time"])
    print(f"Earliest: {df['trans_date_trans_time'].min()}")
    print(f"Latest:   {df['trans_date_trans_time'].max()}")
    print()


def fraud_by_category(df: pd.DataFrame) -> None:
    print("=== FRAUD BY CATEGORY ===")
    grouped = df.groupby("category").agg(
        total=("is_fraud", "size"),
        frauds=("is_fraud", "sum"),
    )
    grouped["fraud_rate_pct"] = (grouped["frauds"] / grouped["total"] * 100).round(2)
    grouped = grouped.sort_values("fraud_rate_pct", ascending=False)
    print(grouped.to_string())
    print()


def fraud_by_hour(df: pd.DataFrame) -> None:
    print("=== FRAUD BY HOUR ===")
    df["hour"] = pd.to_datetime(df["trans_date_trans_time"]).dt.hour
    grouped = df.groupby("hour").agg(
        total=("is_fraud", "size"),
        frauds=("is_fraud", "sum"),
    )
    grouped["fraud_rate_pct"] = (grouped["frauds"] / grouped["total"] * 100).round(2)
    grouped = grouped.sort_index()
    print(grouped.to_string())
    print()


def fraud_by_amount(df: pd.DataFrame) -> None:
    print("=== FRAUD BY AMOUNT ===")
    fraud_amt = df.loc[df["is_fraud"] == 1, "amt"]
    normal_amt = df.loc[df["is_fraud"] == 0, "amt"]
    for label, series in [("Fraud", fraud_amt), ("Non-fraud", normal_amt)]:
        print(f"--- {label} ---")
        print(f"  Count:   {len(series):,}")
        print(f"  Mean:    ${series.mean():.2f}")
        print(f"  Median:  ${series.median():.2f}")
        print(f"  Min:     ${series.min():.2f}")
        print(f"  Max:     ${series.max():.2f}")
        print(f"  Std dev: ${series.std():.2f}")
        print()


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else DATA_PATH
    df = load(path)
    shape_info(df)
    column_types(df)
    missing_values(df)
    fraud_rate(df)
    date_range(df)
    fraud_by_category(df)
    fraud_by_hour(df)
    fraud_by_amount(df)


if __name__ == "__main__":
    main()
