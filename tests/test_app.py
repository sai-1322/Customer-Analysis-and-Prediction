from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
BASE = dict(internet_service="Fiber optic", payment_method="Electronic check",
            monthly_charges=85, support_tickets=2)


def test_pages():
    assert client.get("/").status_code == 200
    s = client.get("/api/summary").json()
    assert s["kpis"]["customers"] >= 100_000
    assert s["metrics"]["recall"] >= 0.82
    assert len(client.get("/api/retention?limit=5").json()) == 5


def test_risk_ordering():
    risky = client.post("/api/predict", json=dict(BASE, contract="Month-to-month",
                        tenure_months=3, avg_resolution_hours=90)).json()
    safe = client.post("/api/predict", json=dict(BASE, contract="Two year",
                       tenure_months=60, avg_resolution_hours=5)).json()
    assert risky["at_risk"] and risky["churn_probability"] > safe["churn_probability"]


def test_bad_input():
    assert client.post("/api/predict", json={"contract": "Weekly"}).status_code == 422
