# Metric Definitions

This document defines every business KPI used in the SQL analysis and the
Power BI dashboard plan: what it means, how it's calculated, and where the
underlying data comes from.

---

## Total Revenue

- **Business definition:** The total dollar amount generated from all order line items.
- **Formula:** `SUM(order_items.quantity * order_items.unit_price)`
- **Source tables:** `order_items`
- **Calculation logic:** Sum quantity × unit_price across every row in order_items. No date or customer filter applied for the headline figure; filtered versions (e.g., by month or category) use the same formula with a WHERE/GROUP BY applied.

## Total Orders

- **Business definition:** The count of distinct orders placed.
- **Formula:** `COUNT(DISTINCT orders.order_id)`
- **Source tables:** `orders`
- **Calculation logic:** Count unique order_id values. When joined to order_items for revenue calculations, DISTINCT is required to avoid double-counting orders that contain multiple line items.

## Average Order Value (AOV)

- **Business definition:** The average amount spent per order.
- **Formula:** `Total Revenue / Total Orders`
- **Source tables:** `orders`, `order_items`
- **Calculation logic:** Sum all order line-item revenue, then divide by the count of distinct orders.

## Units Sold

- **Business definition:** The total number of individual product units purchased across all orders.
- **Formula:** `SUM(order_items.quantity)`
- **Source tables:** `order_items`
- **Calculation logic:** Sum the quantity column across all order line items.

## Unique Customers

- **Business definition:** The number of distinct customers who have placed at least one order.
- **Formula:** `COUNT(DISTINCT orders.customer_id)`
- **Source tables:** `orders`
- **Calculation logic:** Count distinct customer_id values present in the orders table. This differs from the total row count in customers.csv, since some customers have zero orders by design.

## Repeat Customer Rate

- **Business definition:** The percentage of ordering customers who placed more than one order.
- **Formula:** `(Customers with 2+ orders / Total customers who ordered at least once) * 100`
- **Source tables:** `orders`
- **Calculation logic:** Group orders by customer_id and count orders per customer. Customers with a count >= 2 are "repeat customers." Divide that count by the total number of distinct ordering customers, then multiply by 100.

## Month-over-Month (MoM) Revenue Growth

- **Business definition:** The percentage change in revenue from one calendar month to the next.
- **Formula:** `((Current Month Revenue - Previous Month Revenue) / Previous Month Revenue) * 100`
- **Source tables:** `orders`, `order_items`
- **Calculation logic:** Aggregate revenue by calendar month (`FORMAT_DATE('%Y-%m', order_date)`), then use the `LAG()` window function ordered by month to pull the prior month's revenue into the same row for comparison. See `sql/06_window_functions.sql`.

---

## Supporting metrics used in the SQL analysis

| Metric | Formula | Source |
|---|---|---|
| Revenue by Category | `SUM(quantity * unit_price)` grouped by `products.category` | products, order_items |
| Top Products by Revenue | `SUM(quantity * unit_price)` grouped by `product_id`, ranked descending | products, order_items |
| Top Customers by Revenue | `SUM(quantity * unit_price)` grouped by `customer_id`, ranked descending | customers, orders, order_items |
| Cumulative Revenue | Running `SUM() OVER (ORDER BY month)` | orders, order_items |
| Customer Value Segment | `CASE WHEN` bucketing of total customer spend into High Value (>= $2,000) / Medium Value (>= $500) / Standard (< $500) | customers, orders, order_items |

All thresholds (e.g., the $2,000 / $500 segment cutoffs) are illustrative
defaults chosen for this portfolio dataset. In a production setting they
would be validated against actual revenue distribution and business goals.
