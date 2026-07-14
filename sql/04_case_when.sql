-- 04_case_when.sql
-- BigQuery Standard SQL
-- Classifies customers into High Value / Medium Value / Standard tiers
-- based on total lifetime spending.
-- Dataset: ecommerce_analytics

WITH customer_spend AS (
  SELECT
    c.customer_id,
    c.customer_name,
    c.city,
    ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_spend
  FROM `ecommerce_analytics.customers` AS c
  INNER JOIN `ecommerce_analytics.orders` AS o
    ON c.customer_id = o.customer_id
  INNER JOIN `ecommerce_analytics.order_items` AS oi
    ON o.order_id = oi.order_id
  GROUP BY c.customer_id, c.customer_name, c.city
)

SELECT
  customer_id,
  customer_name,
  city,
  total_spend,
  CASE
    WHEN total_spend >= 2000 THEN 'High Value'
    WHEN total_spend >= 500 THEN 'Medium Value'
    ELSE 'Standard'
  END AS customer_segment
FROM customer_spend
ORDER BY total_spend DESC;

-- Segment summary: how many customers and how much revenue per tier
WITH customer_spend AS (
  SELECT
    c.customer_id,
    ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_spend
  FROM `ecommerce_analytics.customers` AS c
  INNER JOIN `ecommerce_analytics.orders` AS o
    ON c.customer_id = o.customer_id
  INNER JOIN `ecommerce_analytics.order_items` AS oi
    ON o.order_id = oi.order_id
  GROUP BY c.customer_id
),
segmented AS (
  SELECT
    customer_id,
    total_spend,
    CASE
      WHEN total_spend >= 2000 THEN 'High Value'
      WHEN total_spend >= 500 THEN 'Medium Value'
      ELSE 'Standard'
    END AS customer_segment
  FROM customer_spend
)
SELECT
  customer_segment,
  COUNT(*) AS customer_count,
  ROUND(SUM(total_spend), 2) AS segment_revenue,
  ROUND(AVG(total_spend), 2) AS avg_spend_per_customer
FROM segmented
GROUP BY customer_segment
ORDER BY segment_revenue DESC;
