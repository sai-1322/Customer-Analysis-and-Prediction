"""Logistic regression. Threshold is picked on VALIDATION data; metrics come from TEST data."""
import json
import sqlite3
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score, precision_recall_curve,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from .config import (CATEGORICAL, DB, FLAGS, MODEL, NUMERIC, OUT, SEED, TARGET_RECALL,
                     add_features)


def action(row):
    if row.m2m and row.delayed:
        return "Escalate open support issues, then offer a 12-month contract incentive"
    if row.delayed:
        return "Priority support callback within 24 hours"
    if row.m2m:
        return "Offer a discounted annual plan"
    if row.tenure_months <= 12:
        return "Onboarding check-in call"
    return "Loyalty benefit and service review"


def main():
    with sqlite3.connect(DB) as con:
        df = add_features(pd.read_sql("SELECT * FROM v_customer_360", con))
    X, y = df[NUMERIC + CATEGORICAL + FLAGS], df["churn"]
    X_tr, X_tmp, y_tr, y_tmp = train_test_split(X, y, test_size=.4, stratify=y, random_state=SEED)
    X_val, X_te, y_val, y_te = train_test_split(X_tmp, y_tmp, test_size=.5, stratify=y_tmp,
                                                random_state=SEED)
    model = Pipeline([
        ("prep", ColumnTransformer([("num", StandardScaler(), NUMERIC),
                                    ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
                                    ("flag", "passthrough", FLAGS)])),
        ("clf", LogisticRegression(max_iter=2000))])
    model.fit(X_tr, y_tr)

    _, rec, thr = precision_recall_curve(y_val, model.predict_proba(X_val)[:, 1])
    threshold = float(thr[np.where(rec[:-1] >= TARGET_RECALL)[0][-1]])
    prob = model.predict_proba(X_te)[:, 1]
    pred = (prob >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_te, pred).ravel()
    metrics = dict(threshold=round(threshold, 4), test_rows=len(y_te),
                   recall=recall_score(y_te, pred), precision=precision_score(y_te, pred),
                   f1=f1_score(y_te, pred), roc_auc=roc_auc_score(y_te, prob),
                   accuracy=accuracy_score(y_te, pred),
                   recall_at_default_0_5=recall_score(y_te, prob >= .5),
                   confusion=dict(tn=int(tn), fp=int(fp), fn=int(fn), tp=int(tp)))
    metrics = {k: round(float(v), 4) if isinstance(v, float) else v for k, v in metrics.items()}

    MODEL.parent.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    joblib.dump(dict(model=model, threshold=threshold), MODEL)
    (OUT / "metrics.json").write_text(json.dumps(metrics, indent=2))

    names = model.named_steps["prep"].get_feature_names_out()
    (pd.DataFrame(dict(feature=[n.split("__", 1)[1] for n in names],
                       coefficient=model.named_steps["clf"].coef_[0].round(4)))
     .sort_values("coefficient", ascending=False)
     .to_csv(OUT / "churn_drivers.csv", index=False))

    # Score everyone; the action list contains only customers who have NOT churned yet.
    df["churn_probability"] = model.predict_proba(X)[:, 1].round(4)
    df["predicted_churn"] = (df.churn_probability >= threshold).astype(int)
    df.to_csv(OUT / "powerbi_customers.csv", index=False)
    risk = df[(df.churn == 0) & (df.predicted_churn == 1)].copy()
    risk["recommended_action"] = risk.apply(action, axis=1)
    risk["revenue_at_risk"] = (risk.churn_probability * risk.monthly_charges).round(2)
    risk = risk.sort_values("revenue_at_risk", ascending=False)[
        ["customer_id", "contract", "tenure_months", "monthly_charges", "avg_resolution_hours",
         "churn_probability", "revenue_at_risk", "recommended_action"]]
    risk.to_csv(OUT / "retention_action_list.csv", index=False)
    with sqlite3.connect(DB) as con:
        risk.to_sql("predictions", con, if_exists="replace", index=False)
    print(json.dumps(metrics, indent=2))
    print(f"Retention list: {len(risk):,} customers")


if __name__ == "__main__":
    main()
