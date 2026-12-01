import json
import sqlite3
from typing import Literal
import joblib
import pandas as pd
from fastapi import FastAPI, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from src.analyze import queries
from src.config import CATEGORICAL, DB, FLAGS, MODEL, NUMERIC, OUT, ROOT, add_features
from src.train import action

app = FastAPI(title="Customer Analysis and Prediction")
bundle = joblib.load(MODEL)


class Customer(BaseModel):
    contract: Literal["Month-to-month", "One year", "Two year"]
    internet_service: Literal["Fiber optic", "DSL", "None"]
    payment_method: Literal["Electronic check", "Mailed check", "Bank transfer", "Credit card"]
    tenure_months: int = Field(ge=1, le=72)
    monthly_charges: float = Field(ge=0, le=500)
    support_tickets: int = Field(ge=0, le=100)
    avg_resolution_hours: float = Field(ge=0, le=720)
    senior_citizen: int = Field(0, ge=0, le=1)


def sql(name):
    with sqlite3.connect(DB) as con:
        return pd.read_sql(queries()[name], con).to_dict("records")


@app.get("/")
def home():
    return FileResponse(ROOT / "app" / "static" / "index.html")


@app.get("/api/summary")
def summary():
    return {"kpis": sql("kpis")[0], "segments": sql("by_driver_segment"),
            "contracts": sql("by_contract"),
            "metrics": json.loads((OUT / "metrics.json").read_text())}


@app.get("/api/retention")
def retention(limit: int = Query(20, ge=1, le=500)):
    with sqlite3.connect(DB) as con:
        return pd.read_sql("SELECT * FROM predictions ORDER BY revenue_at_risk DESC LIMIT ?",
                           con, params=(limit,)).to_dict("records")


@app.post("/api/predict")
def predict(c: Customer):
    data = c.model_dump()
    if data["support_tickets"] == 0:
        data["avg_resolution_hours"] = 0
    df = add_features(pd.DataFrame([data]))
    p = float(bundle["model"].predict_proba(df[NUMERIC + CATEGORICAL + FLAGS])[0, 1])
    risk = p >= bundle["threshold"]
    return {"churn_probability": round(p, 4), "at_risk": bool(risk),
            "action": action(df.iloc[0]) if risk else "No retention action needed"}
