from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "telecom.db"
MODEL = ROOT / "models" / "churn_model.joblib"
OUT = ROOT / "outputs"
SEED = 42
DELAY_HOURS = 48          # a ticket resolved slower than this is a "support delay"
TARGET_RECALL = 0.84
NUMERIC = ["tenure_months", "monthly_charges", "support_tickets", "avg_resolution_hours"]
CATEGORICAL = ["contract", "internet_service", "payment_method"]
FLAGS = ["senior_citizen", "m2m", "delayed", "m2m_delayed"]


def add_features(df):
    """Same feature logic for training and for live predictions."""
    df = df.copy()
    df["m2m"] = (df["contract"] == "Month-to-month").astype(int)
    df["delayed"] = (df["avg_resolution_hours"] > DELAY_HOURS).astype(int)
    df["m2m_delayed"] = df["m2m"] * df["delayed"]
    return df
