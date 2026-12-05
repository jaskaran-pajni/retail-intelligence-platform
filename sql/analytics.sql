-- Run against PostgreSQL after bootstrap; rows are synthetic.
-- 1. Top selling product categories, shipped/completed only.
SELECT p.category, COUNT(*) AS recognized_orders,
       ROUND(SUM(o.quantity * o.unit_price_cents) / 100.0, 2) AS revenue_cad
FROM orders o JOIN products p ON p.product_id = o.product_id
WHERE o.status IN ('completed', 'shipped')
GROUP BY p.category ORDER BY revenue_cad DESC;

-- 2. Customer lifetime value approximation (recognized historical spend, not predictive CLV).
SELECT customer_id, COUNT(*) AS orders,
       ROUND(SUM(quantity * unit_price_cents) / 100.0, 2) AS spend_cad
FROM orders WHERE status IN ('completed', 'shipped')
GROUP BY customer_id ORDER BY spend_cad DESC LIMIT 20;

-- 3. Monthly trend.
SELECT DATE_TRUNC('month', order_date)::date AS month,
       ROUND(SUM(quantity * unit_price_cents) / 100.0, 2) AS revenue_cad
FROM orders WHERE status IN ('completed', 'shipped')
GROUP BY month ORDER BY month;
