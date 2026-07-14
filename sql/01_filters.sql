-- 01_filters.sql
-- BigQuery Standard SQL
-- Demonstrates WHERE, AND/OR, BETWEEN, and IN filtering.
-- Dataset: ecommerce_analytics

-- 1. Products priced between $10 and $100 (BETWEEN)
SELECT
  product_id,
  product_name,
  category,
  price
FROM `ecommerce_analytics.products`
WHERE price BETWEEN 10 AND 100
ORDER BY price DESC;

-- 2. Products in specific categories (IN)
SELECT
  product_id,
  product_name,
  category,
  price
FROM `ecommerce_analytics.products`
WHERE category IN ('beauty', 'fragrances', 'furniture')
ORDER BY category, price DESC;

-- 3. In-stock, discounted products under $50 (AND)
SELECT
  product_id,
  product_name,
  price,
  discount_percentage,
  stock
FROM `ecommerce_analytics.products`
WHERE price < 50
  AND discount_percentage > 0
  AND stock > 0;

-- 4. High-rated OR heavily discounted products (OR)
SELECT
  product_id,
  product_name,
  rating,
  discount_percentage
FROM `ecommerce_analytics.products`
WHERE rating >= 4.5
   OR discount_percentage >= 15;

-- 5. Orders placed in a specific date range, for a subset of cities (combined)
SELECT
  o.order_id,
  o.order_date,
  c.customer_name,
  c.city
FROM `ecommerce_analytics.orders` AS o
INNER JOIN `ecommerce_analytics.customers` AS c
  ON o.customer_id = c.customer_id
WHERE o.order_date BETWEEN '2025-01-01' AND '2025-03-31'
  AND c.city IN ('New York', 'Los Angeles', 'Chicago');
