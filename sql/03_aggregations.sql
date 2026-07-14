-- 03_aggregations.sql
-- BigQuery Standard SQL
-- Demonstrates COUNT, SUM, AVG, MIN, MAX, GROUP BY, HAVING.
-- Dataset: ecommerce_analytics

-- 1. Total revenue, total orders, average order value (core KPIs)
SELECT
  COUNT(DISTINCT o.order_id) AS total_orders,
  ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_revenue,
  ROUND(SUM(oi.quantity * oi.unit_price) / COUNT(DISTINCT o.order_id), 2) AS avg_order_value,
  SUM(oi.quantity) AS units_sold
FROM `ecommerce_analytics.orders` AS o
INNER JOIN `ecommerce_analytics.order_items` AS oi
  ON o.order_id = oi.order_id;

-- 2. Revenue by category
SELECT
  p.category,
  COUNT(DISTINCT o.order_id) AS orders_containing_category,
  SUM(oi.quantity) AS units_sold,
  ROUND(SUM(oi.quantity * oi.unit_price), 2) AS category_revenue,
  ROUND(AVG(oi.unit_price), 2) AS avg_unit_price
FROM `ecommerce_analytics.order_items` AS oi
INNER JOIN `ecommerce_analytics.orders` AS o
  ON oi.order_id = o.order_id
INNER JOIN `ecommerce_analytics.products` AS p
  ON oi.product_id = p.product_id
GROUP BY p.category
ORDER BY category_revenue DESC;

-- 3. Min / max order value per customer, filtered with HAVING
SELECT
  c.customer_id,
  c.customer_name,
  COUNT(DISTINCT o.order_id) AS order_count,
  ROUND(MIN(order_totals.order_total), 2) AS smallest_order,
  ROUND(MAX(order_totals.order_total), 2) AS largest_order,
  ROUND(SUM(order_totals.order_total), 2) AS lifetime_revenue
FROM `ecommerce_analytics.customers` AS c
INNER JOIN `ecommerce_analytics.orders` AS o
  ON c.customer_id = o.customer_id
INNER JOIN (
  SELECT
    order_id,
    SUM(quantity * unit_price) AS order_total
  FROM `ecommerce_analytics.order_items`
  GROUP BY order_id
) AS order_totals
  ON o.order_id = order_totals.order_id
GROUP BY c.customer_id, c.customer_name
HAVING COUNT(DISTINCT o.order_id) >= 2
ORDER BY lifetime_revenue DESC;

-- 4. Product-level performance: units sold and revenue per product
SELECT
  p.product_id,
  p.product_name,
  p.category,
  SUM(oi.quantity) AS units_sold,
  ROUND(SUM(oi.quantity * oi.unit_price), 2) AS product_revenue
FROM `ecommerce_analytics.order_items` AS oi
INNER JOIN `ecommerce_analytics.products` AS p
  ON oi.product_id = p.product_id
GROUP BY p.product_id, p.product_name, p.category
HAVING SUM(oi.quantity) > 5
ORDER BY product_revenue DESC;
