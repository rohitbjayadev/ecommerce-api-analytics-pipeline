# Data Dictionary

This document describes every field in the four processed relational tables
that feed the SQL analysis, BigQuery dataset, and Power BI dashboard.

## products.csv

| Field | Definition | Data Type | Source |
|---|---|---|---|
| product_id | Unique identifier for a product | Integer | DummyJSON API (`id`) |
| product_name | Product title, trimmed of leading/trailing whitespace | String | DummyJSON API (`title`) |
| category | Product category, standardized to lowercase | String | DummyJSON API (`category`) |
| brand | Manufacturer or brand name (may be null for unbranded groceries) | String | DummyJSON API (`brand`) |
| price | Original list price in USD before discount | Float | DummyJSON API (`price`) |
| discount_percentage | Percentage discount applied to the list price (0-100) | Float | DummyJSON API (`discountPercentage`) |
| rating | Average customer rating on a 0-5 scale | Float | DummyJSON API (`rating`) |
| stock | Units currently available in inventory | Integer | DummyJSON API (`stock`) |
| discounted_price | Calculated: `price * (1 - discount_percentage / 100)` | Float | Derived (clean_products.py) |
| stock_value | Calculated: `discounted_price * stock` | Float | Derived (clean_products.py) |

## customers.csv

| Field | Definition | Data Type | Source |
|---|---|---|---|
| customer_id | Unique identifier for a customer | Integer | Synthetic (generate_transaction_data.py) |
| customer_name | Full name of the customer | String | Synthetic (generate_transaction_data.py) |
| city | Customer's city of residence | String | Synthetic (generate_transaction_data.py) |
| signup_date | Date the customer created their account | Date (YYYY-MM-DD) | Synthetic (generate_transaction_data.py) |

## orders.csv

| Field | Definition | Data Type | Source |
|---|---|---|---|
| order_id | Unique identifier for an order | Integer | Synthetic (generate_transaction_data.py) |
| customer_id | Foreign key referencing customers.customer_id | Integer | Synthetic (generate_transaction_data.py) |
| order_date | Date the order was placed | Date (YYYY-MM-DD) | Synthetic (generate_transaction_data.py) |

## order_items.csv

| Field | Definition | Data Type | Source |
|---|---|---|---|
| order_item_id | Unique identifier for an order line item | Integer | Synthetic (generate_transaction_data.py) |
| order_id | Foreign key referencing orders.order_id | Integer | Synthetic (generate_transaction_data.py) |
| product_id | Foreign key referencing products.product_id | Integer | Synthetic (generate_transaction_data.py) |
| quantity | Number of units of the product purchased in this line item | Integer | Synthetic (generate_transaction_data.py) |
| unit_price | Price per unit at the time of the order (captured from the cleaned product price) | Float | Synthetic (generate_transaction_data.py) |

## Notes on data provenance

- **products.csv** is derived from real, live data pulled from the public
  [DummyJSON Products API](https://dummyjson.com/products). It is real
  sample e-commerce catalog data, not fabricated.
- **customers.csv, orders.csv, and order_items.csv** are entirely
  **synthetic** and generated with a fixed random seed (42) purely to give
  this portfolio project realistic relational data to analyze. They do not
  represent real people, real purchases, or real transactions.
