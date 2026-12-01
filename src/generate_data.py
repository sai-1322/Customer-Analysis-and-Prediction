"""Creates SYNTHETIC telecom data. The churn pattern is deliberately built in."""
import sqlite3
import numpy as np
import pandas as pd
from .config import DB, ROOT, SEED, DELAY_HOURS

N = 120_000


def main():
    rng = np.random.default_rng(SEED)
    contract = rng.choice(["Month-to-month", "One year", "Two year"], N, p=[.55, .25, .20])
    m2m = contract == "Month-to-month"
    tenure = np.clip(rng.gamma(2.0, np.where(m2m, 9, 18)), 1, 72).astype(int)
    internet = rng.choice(["Fiber optic", "DSL", "None"], N, p=[.45, .35, .20])
    base = pd.Series(internet).map({"Fiber optic": 85, "DSL": 55, "None": 22}).to_numpy()
    charges = np.round(np.clip(rng.normal(base, 10), 18, 120), 2)
    payment = rng.choice(["Electronic check", "Mailed check", "Bank transfer", "Credit card"],
                         N, p=[.34, .22, .22, .22])
    senior = rng.binomial(1, .16, N)
    tickets = rng.poisson(1.4, N)
    slow = rng.random(N) < np.where(m2m, .55, .30)
    hours = np.where(slow, rng.uniform(DELAY_HOURS + 1, 120, N), rng.uniform(1, DELAY_HOURS, N))
    hours = np.round(np.where(tickets == 0, 0, hours), 1)
    delayed = hours > DELAY_HOURS

    z = (2.2 * (m2m & delayed) + 0.9 * m2m + 0.8 * delayed
         - 0.018 * (tenure - 20) + 0.010 * (charges - 60)
         + 0.35 * (payment == "Electronic check") + 0.2 * senior + 0.08 * tickets)
    lo, hi = -15.0, 5.0                      # solve intercept for ~26% churn
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if (1 / (1 + np.exp(-(z + mid)))).mean() < .26 else (lo, mid)
    churn = rng.binomial(1, 1 / (1 + np.exp(-(z + mid))))

    ids = [f"C{i:06d}" for i in range(1, N + 1)]
    customers = pd.DataFrame(dict(customer_id=ids, senior_citizen=senior, tenure_months=tenure,
                                  contract=contract, internet_service=internet,
                                  payment_method=payment, monthly_charges=charges, churn=churn))
    support = pd.DataFrame(dict(customer_id=ids, support_tickets=tickets, avg_resolution_hours=hours))

    DB.parent.mkdir(exist_ok=True)
    with sqlite3.connect(DB) as con:
        con.executescript((ROOT / "sql" / "schema.sql").read_text())
        customers.to_sql("customers", con, if_exists="append", index=False)
        support.to_sql("support", con, if_exists="append", index=False)
    print(f"Loaded {N:,} synthetic customers into {DB}")


if __name__ == "__main__":
    main()
