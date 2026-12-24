"""VEYRITH API. Run from the project root: uvicorn api:app --reload"""
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from explain import score

bundle = joblib.load("demo/model.joblib")
sample = pd.read_parquet("demo/sample.parquet")
# score everything once, when the server starts
scored = sample.join(pd.DataFrame(score(sample, bundle), index=sample.index))
scored["id"] = scored.index
scored["time"] = scored["trans_date_trans_time"].astype(str)
COLUMNS = ["id", "time", "amt", "category", "score", "level", "action"]

app = FastAPI(title="VEYRITH API")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"],
                   allow_methods=["*"], allow_headers=["*"])


class Transaction(BaseModel):
    """Features of one transaction. History fields are empty for a new card."""
    hour: int = Field(ge=0, le=23)
    day_of_week: int = Field(ge=0, le=6)
    age: float = Field(ge=0)
    category: str
    amt: float = Field(gt=0)
    amt_to_avg: float | None = None
    secs_since_prev: float | None = None
    txn_1h: int = Field(ge=0)
    txn_24h: int = Field(ge=0)
    dist_mi: float = Field(ge=0)


@app.get("/summary")
def summary():
    high = scored[scored["level"] == "High"]
    return {"total": len(scored),
            "high": len(high),
            "medium": int((scored["level"] == "Medium").sum()),
            "high_by_category": high["category"].value_counts().to_dict()}


@app.get("/transactions")
def transactions(level: Literal["High", "Medium", "Low"] = "High", limit: int = 100):
    rows = scored[scored["level"] == level].sort_values("score", ascending=False)
    return rows[COLUMNS].head(max(0, min(limit, 500))).to_dict("records")


@app.get("/transactions/{case_id}")
def case(case_id: int):
    if case_id not in scored.index:
        raise HTTPException(404, "Transaction not found")
    row = scored.loc[[case_id]]
    return row[COLUMNS + ["reasons"]].to_dict("records")[0]


@app.post("/score")
def score_one(tx: Transaction):
    if tx.category not in bundle["categories"].categories:
        raise HTTPException(422, "Unknown category")
    row = pd.DataFrame([tx.model_dump()])
    row[["amt_to_avg", "secs_since_prev"]] = row[["amt_to_avg", "secs_since_prev"]].astype(float)
    return score(row, bundle)[0]