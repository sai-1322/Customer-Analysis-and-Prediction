DROP VIEW IF EXISTS v_customer_360;
DROP TABLE IF EXISTS predictions;
DROP TABLE IF EXISTS support;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id      TEXT PRIMARY KEY,
    senior_citizen   INTEGER NOT NULL,
    tenure_months    INTEGER NOT NULL,
    contract         TEXT NOT NULL,
    internet_service TEXT NOT NULL,
    payment_method   TEXT NOT NULL,
    monthly_charges  REAL NOT NULL,
    churn            INTEGER NOT NULL CHECK (churn IN (0,1))
);

CREATE TABLE support (
    customer_id          TEXT PRIMARY KEY REFERENCES customers(customer_id),
    support_tickets      INTEGER NOT NULL,
    avg_resolution_hours REAL NOT NULL
);

CREATE VIEW v_customer_360 AS
SELECT c.*, s.support_tickets, s.avg_resolution_hours,
       CASE WHEN s.avg_resolution_hours > 48 THEN 1 ELSE 0 END AS support_delayed
FROM customers c JOIN support s USING (customer_id);
