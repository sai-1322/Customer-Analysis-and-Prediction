-- name: kpis
SELECT COUNT(*) AS customers, SUM(churn) AS churned,
       ROUND(100.0*AVG(churn),2) AS churn_rate_pct,
       ROUND(SUM(CASE WHEN churn=1 THEN monthly_charges ELSE 0 END),2) AS monthly_revenue_lost
FROM v_customer_360;

-- name: by_contract
SELECT contract, COUNT(*) AS customers, SUM(churn) AS churned,
       ROUND(100.0*AVG(churn),2) AS churn_rate_pct
FROM v_customer_360 GROUP BY contract ORDER BY churn_rate_pct DESC;

-- name: by_driver_segment
SELECT CASE WHEN contract='Month-to-month' THEN 'Month-to-month' ELSE 'Long contract' END
       || ' / ' || CASE WHEN support_delayed=1 THEN 'delayed support' ELSE 'no delay' END AS segment,
       COUNT(*) AS customers, SUM(churn) AS churned,
       ROUND(100.0*AVG(churn),2) AS churn_rate_pct,
       ROUND(100.0*SUM(churn)/(SELECT SUM(churn) FROM v_customer_360),2) AS share_of_all_churn_pct,
       ROUND(100.0*COUNT(*)/(SELECT COUNT(*) FROM v_customer_360),2) AS share_of_customers_pct
FROM v_customer_360 GROUP BY segment ORDER BY share_of_all_churn_pct DESC;

-- name: by_tenure
SELECT CASE WHEN tenure_months<=12 THEN '01-12' WHEN tenure_months<=24 THEN '13-24'
            WHEN tenure_months<=48 THEN '25-48' ELSE '49-72' END AS tenure_band,
       COUNT(*) AS customers, ROUND(100.0*AVG(churn),2) AS churn_rate_pct
FROM v_customer_360 GROUP BY tenure_band ORDER BY tenure_band;
