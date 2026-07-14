# E-Commerce API Analytics Pipeline

A portfolio-ready, end-to-end data analytics project that pulls live product
data from a REST API, cleans and models it into a relational schema, and
analyzes it with SQL (BigQuery Standard SQL), with a documented plan for a
Power BI dashboard on top.

Built to demonstrate the core skill set for a Junior Data Analyst role: API
integration, JSON handling, Python/Pandas data cleaning, relational
modeling, SQL (filters, joins, aggregations, CASE WHEN, CTEs, window
functions), data validation, and business metric documentation.

---

## Project Overview

The pipeline fetches real product data from a public e-commerce API,
profiles and cleans it with Pandas, and pairs it with synthetically
generated customers/orders/order_items so there's a full relational model
to analyze. SQL scripts (written in BigQuery Standard SQL) then answer
common e-commerce business questions: revenue trends, top products, top
customers, customer segmentation, and month-over-month growth.

## Problem Statement

E-commerce businesses need to answer recurring questions from raw
transactional data: *How much revenue are we generating? Which products
and categories perform best? Are we retaining customers? Is revenue
growing month over month?* This project builds the pipeline a Junior Data
Analyst would build to turn raw API/JSON data into answers to those
questions.

## Architecture

```
REST API (DummyJSON)
      │
      ▼
Raw JSON (data/raw/products_raw.json)
      │
      ▼
Python / Pandas: profiling → cleaning → transformation
      │
      ▼
Relational CSV tables (data/processed/*.csv)
   customers → orders → order_items → products
      │
      ▼
Google BigQuery (manual upload)
      │
      ▼
SQL Analytics (filters, joins, aggregations, CASE WHEN, CTEs, window functions)
      │
      ▼
Power BI-ready reporting (dashboard plan + exportable CSVs)
```

## Data Source

- **API:** [DummyJSON Products API](https://dummyjson.com/products) — a free, public, mock e-commerce REST API.
- **Real vs. synthetic data:** The `products` table comes from real API
  data. The `customers`, `orders`, and `order_items` tables are
  **synthetically generated** (fixed random seed = 42) because DummyJSON
  does not provide real transactional data. This is documented wherever it
  matters — see [Limitations](#limitations) below.

## Tech Stack

- Python 3
- Pandas
- Requests
- REST API / JSON
- SQL (BigQuery Standard SQL)
- Google BigQuery
- Power BI

## Project Structure

```
ecommerce-api-analytics-pipeline/
├── data/
│   ├── raw/                     # Unmodified API response
│   └── processed/               # Cleaned, relational CSV tables
├── python/
│   ├── fetch_api_data.py        # Step 1: pull data from the API
│   ├── profile_data.py          # Step 2: profile the raw data
│   ├── clean_products.py        # Step 3: clean & transform products
│   ├── generate_transaction_data.py  # Step 4: synthetic customers/orders/order_items
│   └── validate_data.py         # Step 5: data quality checks
├── sql/
│   ├── 01_filters.sql
│   ├── 02_joins.sql
│   ├── 03_aggregations.sql
│   ├── 04_case_when.sql
│   ├── 05_ctes.sql
│   └── 06_window_functions.sql
├── docs/
│   ├── data_dictionary.md
│   └── metric_definitions.md
├── screenshots/                 # (empty — see Limitations)
├── dashboard/                   # Power BI-ready CSV export goes here
├── requirements.txt
└── README.md
```

## Data Pipeline

| Step | Script | What it does |
|---|---|---|
| 1 | `fetch_api_data.py` | GETs all products from DummyJSON (`?limit=0`), handles timeout/HTTP/connection/JSON errors, saves the raw response unmodified to `data/raw/products_raw.json`. |
| 2 | `profile_data.py` | Reports row count, columns, dtypes, missing values, duplicate IDs, unique categories, price/rating ranges, and invalid numeric values — on the **raw**, uncleaned data. |
| 3 | `clean_products.py` | Renames fields to snake_case, drops duplicate IDs, trims text, lowercases categories, converts numeric fields, drops rows missing critical fields, and calculates `discounted_price` and `stock_value`. Outputs `data/processed/products.csv`. |
| 4 | `generate_transaction_data.py` | Generates reproducible synthetic `customers.csv`, `orders.csv`, and `order_items.csv` that reference the real product catalog, with full referential integrity and some customers intentionally left with zero orders. |
| 5 | `validate_data.py` | Runs uniqueness, non-null, numeric-range, and foreign-key checks across all four tables and prints a PASSED/FAILED report. |

## Relational Data Model

```
customers (1) ──< orders (1) ──< order_items >── (1) products
```

- One customer can place many orders.
- One order can contain many order_items (many products).
- Every order_item references exactly one product and one order.
- Some customers intentionally have zero orders (for LEFT JOIN examples).

See `docs/data_dictionary.md` for the full field-by-field definition of
every table.

## Data Quality Checks

`validate_data.py` checks:

- `product_id` is unique and non-null
- `price >= 0`
- `discount_percentage` between 0 and 100
- `rating` within the valid 0-5 source range
- `stock >= 0`
- `quantity > 0`
- `order_id` is non-null
- All foreign keys (`orders.customer_id`, `order_items.order_id`, `order_items.product_id`) reference valid rows

On the current processed data, all checks **PASSED**.

## SQL Analysis

All SQL is written in **BigQuery Standard SQL** and targets a dataset
named `ecommerce_analytics`.

| File | Demonstrates |
|---|---|
| `01_filters.sql` | WHERE, AND/OR, BETWEEN, IN |
| `02_joins.sql` | INNER JOIN, multi-table JOIN, LEFT JOIN (customers with no orders) |
| `03_aggregations.sql` | COUNT, SUM, AVG, MIN, MAX, GROUP BY, HAVING |
| `04_case_when.sql` | CASE WHEN customer segmentation (High/Medium/Standard) |
| `05_ctes.sql` | WITH/CTEs to calculate customer revenue and surface top customers |
| `06_window_functions.sql` | ROW_NUMBER, RANK PARTITION BY, LAG for MoM comparison, cumulative SUM() OVER() |

Every query in every file was sanity-tested against the actual generated
data (via a local SQL engine loaded with the same CSVs) to confirm the
logic and joins execute correctly before being written up as BigQuery
Standard SQL. They still need to be run inside your own BigQuery project
against your own uploaded tables — see [BigQuery Setup](#bigquery-setup).

## Business Metrics

- Total Revenue
- Total Orders
- Average Order Value
- Units Sold
- Unique Customers
- Repeat Customer Rate
- Month-over-Month Revenue Growth

Full formulas and calculation logic are documented in
`docs/metric_definitions.md`.

## BigQuery Setup

This project does **not** upload data to BigQuery automatically. To load it
yourself:

1. Create (or open) a Google Cloud project with BigQuery enabled.
2. Create a dataset named `ecommerce_analytics` (matches the dataset name used in every SQL file).
3. For each processed CSV in `data/processed/` (`products.csv`, `customers.csv`, `orders.csv`, `order_items.csv`):
   - In the BigQuery console, go to your dataset → **Create Table**.
   - Source: **Upload**, select the CSV file.
   - Table name: matches the CSV filename without the extension (e.g., `products`).
   - Schema: choose **Auto-detect**, then confirm date/numeric types look correct.
4. Once all four tables are loaded, run the queries in `sql/01_filters.sql` through `sql/06_window_functions.sql` directly in the BigQuery query editor.

## Power BI Dashboard Plan

No `.pbix` file is included — building the dashboard is a manual step, described here. You can connect Power BI directly to BigQuery, or export SQL query results as CSVs into the `dashboard/` folder and load those.

**KPI cards:**
- Total Revenue
- Total Orders
- Average Order Value
- Units Sold
- Unique Customers

**Visuals:**
- Monthly Revenue Trend (line chart, from the CTE in `06_window_functions.sql`)
- Revenue by Category (bar chart, from `03_aggregations.sql`)
- Top 10 Products by Revenue (bar chart, from `06_window_functions.sql` product ranking)
- Orders by City (map or bar chart, joining `orders` → `customers`)
- Customer Value Distribution (histogram or bar chart, from `04_case_when.sql` segmentation)

**Slicers:**
- Order Date
- Product Category
- City

**Steps to build it:**
1. Open Power BI Desktop → Get Data → Google BigQuery (or import the exported CSVs).
2. Load the four tables (or query results) and confirm relationships mirror the relational model above (customer_id, order_id, product_id).
3. Add the KPI cards and visuals listed above, referencing the fields/metrics defined in `docs/metric_definitions.md`.
4. Add the three slicers and connect them to all visuals.
5. Save and publish according to your own Power BI workspace setup.

## How to Run

```bash
# From the repository root
pip install -r requirements.txt

python python/fetch_api_data.py
python python/profile_data.py
python python/clean_products.py
python python/generate_transaction_data.py
python python/validate_data.py
```

Each script prints its own status output (rows processed, files saved,
pass/fail counts) so you can confirm each step before moving to the next.

## Limitations

- **DummyJSON is a mock API.** Its product catalog is realistic but not a real store's live inventory.
- **Customers, orders, and order_items are synthetic**, generated with a fixed seed purely to give this project a relational dataset to analyze. They do not represent real people or real purchases. This is called out explicitly in `docs/data_dictionary.md`.
- **BigQuery upload and Power BI dashboard creation are manual steps** you must complete yourself — this repository does not claim to have executed them, and no screenshots or exported dashboard results are included. The `screenshots/` folder is left empty for you to populate after you complete those manual steps.
- **DummyJSON's default response caps at 30 products per request**; `fetch_api_data.py` requests `limit=0` to pull the full catalog (194 products as of this writing), but catalog size may change over time since it's a live third-party API.
- Customer segmentation thresholds in `04_case_when.sql` ($2,000 / $500) are illustrative defaults, not derived from statistical analysis of a real revenue distribution.

## Future Improvements

- Add incremental/scheduled fetching instead of a full pull each run.
- Add automated tests (pytest) for the cleaning and validation logic.
- Parameterize the BigQuery dataset/project name via a config file instead of hardcoding it in each SQL file.
- Add a scheduled BigQuery → Power BI refresh instead of manual CSV export.
- Extend synthetic data generation to model seasonality or promotional spikes.
