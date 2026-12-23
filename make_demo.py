"""Create the small files the dashboard uses. Run once: python3 make_demo.py"""
import os
import shutil
import pandas as pd

val = pd.read_parquet("data/features_val.parquet")
# more fraud than in real life, so the demo has alerts to look at
sample = pd.concat([val[val["is_fraud"] == 1].sample(100, random_state=42),
                    val[val["is_fraud"] == 0].sample(1900, random_state=42)])
os.makedirs("demo", exist_ok=True)
sample.sample(frac=1, random_state=42).to_parquet("demo/sample.parquet", index=False)
shutil.copy("data/model.joblib", "demo/model.joblib")
print("Created demo/sample.parquet and demo/model.joblib")