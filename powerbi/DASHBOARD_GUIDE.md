# Build the Power BI dashboard (about 45 minutes, Power BI Desktop)

1. Run `python run_pipeline.py`.
2. Get data > Text/CSV: load `outputs/powerbi_customers.csv`, `retention_action_list.csv`, `churn_drivers.csv`.
   Keep table names equal to file names.
3. Model view: relate `powerbi_customers[customer_id]` to `retention_action_list[customer_id]` (1:1).
4. View > Themes > Browse: `powerbi/theme.json`.
5. Add the measures in `powerbi/measures.dax`. Format the rate and share as %.

## Page 1: Overview
- Cards: Total Customers, Churn Rate, Driver Share of Churn, Monthly Revenue Lost
- Column chart: Churn Rate by contract
- Slicers: contract, internet_service

## Page 2: Churn drivers
- Matrix: rows m2m, columns delayed, values Churn Rate and Churned Customers
- Bar chart: churn_drivers[feature] by coefficient
- Line chart: Churn Rate by tenure_months

## Page 3: Retention action list
- Cards: At Risk Customers, Revenue At Risk
- Table: customer_id, contract, churn_probability, revenue_at_risk, recommended_action (sort by revenue_at_risk)
- Slicer: recommended_action

Check: Churn Rate and Driver Share of Churn must match `outputs/kpis.csv` and `by_driver_segment.csv`.
