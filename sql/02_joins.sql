-- 02_joins.sql
-- BigQuery Standard SQL
-- Demonstrates INNER JOIN, multi-table JOIN, and LEFT JOIN.
-- Dataset: ecommerce_analytics

-- 1. INNER JOIN: orders with their customer details
SELECT
  o.order_id,
  o.order_date,
  c.customer_id,
  c.customer_name,
  c.city
FROM `ecommerce_analytics.orders` AS o
INNER JOIN `ecommerce_analytics.customers` AS c
  ON o.customer_id = c.customer_id
ORDER BY o.order_date;

-- 2. Multi-table JOIN: full order detail across all four tables
SELECT
  c.customer_id,
  c.customer_name,
  c.city,
  o.order_id,
  o.order_date,
  p.product_id,
  p.product_name,
  p.category,
  oi.quantity,
  oi.unit_price,
  ROUND(oi.quantity * oi.unit_price, 2) AS line_revenue
FROM `ecommerce_analytics.customers` AS c
INNER JOIN `ecommerce_analytics.orders` AS o
  ON c.customer_id = o.customer_id
INNER JOIN `ecommerce_analytics.order_items` AS oi
  ON o.order_id = oi.order_id
INNER JOIN `ecommerce_analytics.products` AS p
  ON oi.product_id = p.product_id
ORDER BY o.order_date, o.order_id;

-- 3. LEFT JOIN: identify customers who have never placed an order
SELECT
  c.customer_id,
  c.customer_name,
  c.city,
  c.signup_date,
  o.order_id
FROM `ecommerce_analytics.customers` AS c
LEFT JOIN `ecommerce_analytics.orders` AS o
  ON c.customer_id = o.customer_id
WHERE o.order_id IS NULL
ORDER BY c.signup_date;
