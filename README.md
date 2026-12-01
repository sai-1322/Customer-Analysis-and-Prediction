# Customer Analysis and Prediction

Telecom churn analysis: Python, SQL (SQLite), logistic regression, FastAPI web app, Power BI.

**Data is synthetic.** The churn pattern was designed into the generator, so the results
demonstrate the pipeline; they are not findings about real customers.

## Run
    pip install -r requirements.txt
    python run_pipeline.py
    uvicorn app.main:app --reload      # http://127.0.0.1:8000
    python -m pytest

## Layout
    sql/        schema and analysis queries
    src/        data generation, analysis, model training
    app/        API and web page
    powerbi/    DAX measures, theme, dashboard build guide
    outputs/    created by the pipeline (CSVs for Power BI, metrics.json)

## Results (synthetic, seed 42)
- 120,000 customers, 25.9% churn
- Month-to-month AND support resolution over 48h: 22.8% of customers, 68.4% of churn
- Test recall 84.2%, precision 48.7%, ROC AUC 0.867
- Recall comes from lowering the decision threshold (chosen on validation data);
  about half of flagged customers do not churn.

## Limits
- Association, not proof that contracts or delays cause churn.
- Support data has no timestamps; with real data, use only tickets before the churn date.
- No authentication; do not expose the app publicly.
