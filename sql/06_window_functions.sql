-- 06_window_functions.sql
-- BigQuery Standard SQL
-- Demonstrates ROW_NUMBER, RANK PARTITION BY, LAG, month-over-month growth,
-- and cumulative SUM() OVER().
-- Dataset: ecommerce_analytics

-- 1. ROW_NUMBER: rank each customer's orders chronologically (1st order, 2nd order, ...)
SELECT
  o.customer_id,
  o.order_id,
  o.order_date,
  ROW_NUMBER() OVER (
    PARTITION BY o.customer_id
    ORDER BY o.order_date
  ) AS order_sequence_number
FROM `ecommerce_analytics.orders` AS o
ORDER BY o.customer_id, order_sequence_number;

-- 2. RANK with PARTITION BY category: rank products by revenue within their category
WITH product_revenue AS (
  SELECT
    p.product_id,
    p.product_name,
    p.category,
    SUM(oi.quantity * oi.unit_price) AS revenue
  FROM `ecommerce_analytics.order_items` AS oi
  INNER JOIN `ecommerce_analytics.products` AS p
    ON oi.product_id = p.product_id
  GROUP BY p.product_id, p.product_name, p.category
)
SELECT
  product_id,
  product_name,
  category,
  ROUND(revenue, 2) AS revenue,
  RANK() OVER (
    PARTITION BY category
    ORDER BY revenue DESC
  ) AS rank_in_category
FROM product_revenue
ORDER BY category, rank_in_category;

-- 3. Monthly revenue with LAG() for month-over-month comparison and growth %
WITH monthly_revenue AS (
  SELECT
    FORMAT_DATE('%Y-%m', o.order_date) AS revenue_month,
    ROUND(SUM(oi.quantity * oi.unit_price), 2) AS monthly_revenue
  FROM `ecommerce_analytics.orders` AS o
  INNER JOIN `ecommerce_analytics.order_items` AS oi
    ON o.order_id = oi.order_id
  GROUP BY revenue_month
)
SELECT
  revenue_month,
  monthly_revenue,
  LAG(monthly_revenue) OVER (ORDER BY revenue_month) AS previous_month_revenue,
  ROUND(
    monthly_revenue - LAG(monthly_revenue) OVER (ORDER BY revenue_month),
    2
  ) AS revenue_change,
  ROUND(
    SAFE_DIVIDE(
      monthly_revenue - LAG(monthly_revenue) OVER (ORDER BY revenue_month),
      LAG(monthly_revenue) OVER (ORDER BY revenue_month)
    ) * 100,
    2
  ) AS mom_growth_percent
FROM monthly_revenue
ORDER BY revenue_month;

-- 4. Cumulative revenue over time using SUM() OVER()
WITH monthly_revenue AS (
  SELECT
    FORMAT_DATE('%Y-%m', o.order_date) AS revenue_month,
    SUM(oi.quantity * oi.unit_price) AS monthly_revenue
  FROM `ecommerce_analytics.orders` AS o
  INNER JOIN `ecommerce_analytics.order_items` AS oi
    ON o.order_id = oi.order_id
  GROUP BY revenue_month
)
SELECT
  revenue_month,
  ROUND(monthly_revenue, 2) AS monthly_revenue,
  ROUND(
    SUM(monthly_revenue) OVER (ORDER BY revenue_month ROWS UNBOUNDED PRECEDING),
    2
  ) AS cumulative_revenue
FROM monthly_revenue
ORDER BY revenue_month;
