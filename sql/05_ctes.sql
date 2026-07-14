-- 05_ctes.sql
-- BigQuery Standard SQL
-- Uses WITH / CTEs to calculate customer revenue and surface top customers.
-- Dataset: ecommerce_analytics

WITH order_revenue AS (
  -- Step 1: revenue per order
  SELECT
    order_id,
    SUM(quantity * unit_price) AS order_total
  FROM `ecommerce_analytics.order_items`
  GROUP BY order_id
),

customer_revenue AS (
  -- Step 2: roll order revenue up to the customer level
  SELECT
    c.customer_id,
    c.customer_name,
    c.city,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(orr.order_total), 2) AS total_revenue,
    ROUND(SUM(orr.order_total) / COUNT(DISTINCT o.order_id), 2) AS avg_order_value
  FROM `ecommerce_analytics.customers` AS c
  INNER JOIN `ecommerce_analytics.orders` AS o
    ON c.customer_id = o.customer_id
  INNER JOIN order_revenue AS orr
    ON o.order_id = orr.order_id
  GROUP BY c.customer_id, c.customer_name, c.city
)

-- Step 3: top 10 customers by total revenue
SELECT
  customer_id,
  customer_name,
  city,
  total_orders,
  total_revenue,
  avg_order_value
FROM customer_revenue
ORDER BY total_revenue DESC
LIMIT 10;
