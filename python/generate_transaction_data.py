"""
generate_transaction_data.py

Generates reproducible SYNTHETIC relational data (customers, orders,
order_items) that references the real, cleaned product catalog. This data
does not represent real transactions or real people -- it exists purely so
this portfolio project has something to JOIN, GROUP BY, and aggregate in
SQL / BigQuery / Power BI.

Relational model:
    customers (1) -> (many) orders (1) -> (many) order_items (many) -> (1) products

Design choices:
    - A fixed random seed (42) makes the output reproducible on every run.
    - Some customers intentionally receive zero orders, so the SQL LEFT JOIN
      examples have something meaningful to demonstrate.
    - Order dates are spread across multiple months so month-over-month
      analysis in SQL has real variation to show.

Run from the repository root (after clean_products.py has produced
data/processed/products.csv):
    python python/generate_transaction_data.py
"""

import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PRODUCTS_PATH = PROJECT_ROOT / "data" / "processed" / "products.csv"
CUSTOMERS_PATH = PROJECT_ROOT / "data" / "processed" / "customers.csv"
ORDERS_PATH = PROJECT_ROOT / "data" / "processed" / "orders.csv"
ORDER_ITEMS_PATH = PROJECT_ROOT / "data" / "processed" / "order_items.csv"

RANDOM_SEED = 42
NUM_CUSTOMERS = 60
PCT_CUSTOMERS_WITH_NO_ORDERS = 0.15  # for LEFT JOIN examples
MIN_ORDERS_PER_ACTIVE_CUSTOMER = 1
MAX_ORDERS_PER_ACTIVE_CUSTOMER = 5
MIN_ITEMS_PER_ORDER = 1
MAX_ITEMS_PER_ORDER = 4

# Order dates span 6 months so month-over-month SQL analysis has variation.
DATE_RANGE_START = date(2025, 1, 1)
DATE_RANGE_END = date(2025, 6, 30)

FIRST_NAMES = [
    "James", "Mary", "Robert", "Patricia", "John", "Jennifer", "Michael",
    "Linda", "David", "Elizabeth", "William", "Barbara", "Richard", "Susan",
    "Joseph", "Jessica", "Thomas", "Sarah", "Charles", "Karen", "Daniel",
    "Nancy", "Matthew", "Lisa", "Anthony", "Betty", "Mark", "Margaret",
    "Donald", "Sandra", "Steven", "Ashley", "Paul", "Kimberly", "Andrew",
    "Emily", "Joshua", "Donna", "Kenneth", "Michelle",
]
LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller",
    "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez",
    "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin",
]
CITIES = [
    "New York", "Los Angeles", "Chicago", "Houston", "Phoenix",
    "Philadelphia", "San Antonio", "San Diego", "Dallas", "Austin",
    "San Jose", "Seattle", "Denver", "Boston", "Miami",
]


def random_date(rng: random.Random, start: date, end: date) -> date:
    delta_days = (end - start).days
    return start + timedelta(days=rng.randint(0, delta_days))


def generate_customers(rng: random.Random) -> pd.DataFrame:
    rows = []
    for customer_id in range(1, NUM_CUSTOMERS + 1):
        first = rng.choice(FIRST_NAMES)
        last = rng.choice(LAST_NAMES)
        city = rng.choice(CITIES)
        # Signup dates spread a bit before the order window so signup always
        # precedes any orders that customer might place.
        signup_date = random_date(rng, date(2024, 9, 1), date(2025, 5, 1))
        rows.append({
            "customer_id": customer_id,
            "customer_name": f"{first} {last}",
            "city": city,
            "signup_date": signup_date.isoformat(),
        })
    return pd.DataFrame(rows)


def generate_orders(rng: random.Random, customers_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    order_id = 1
    customer_ids = customers_df["customer_id"].tolist()

    # Decide upfront which customers get zero orders (for LEFT JOIN demos).
    num_no_order_customers = max(1, int(len(customer_ids) * PCT_CUSTOMERS_WITH_NO_ORDERS))
    no_order_customers = set(rng.sample(customer_ids, num_no_order_customers))

    for customer_id in customer_ids:
        if customer_id in no_order_customers:
            continue
        num_orders = rng.randint(MIN_ORDERS_PER_ACTIVE_CUSTOMER, MAX_ORDERS_PER_ACTIVE_CUSTOMER)
        for _ in range(num_orders):
            order_date = random_date(rng, DATE_RANGE_START, DATE_RANGE_END)
            rows.append({
                "order_id": order_id,
                "customer_id": customer_id,
                "order_date": order_date.isoformat(),
            })
            order_id += 1
    return pd.DataFrame(rows)


def generate_order_items(rng: random.Random, orders_df: pd.DataFrame, products_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    order_item_id = 1
    product_records = products_df[["product_id", "price"]].to_dict("records")

    for order_id in orders_df["order_id"]:
        num_items = rng.randint(MIN_ITEMS_PER_ORDER, MAX_ITEMS_PER_ORDER)
        chosen_products = rng.sample(product_records, k=min(num_items, len(product_records)))
        for product in chosen_products:
            quantity = rng.randint(1, 5)
            # unit_price is captured at time of "sale" from the cleaned
            # product price, matching how real order-line data is stored
            # (price can change later, but the historical order line should not).
            rows.append({
                "order_item_id": order_item_id,
                "order_id": order_id,
                "product_id": product["product_id"],
                "quantity": quantity,
                "unit_price": product["price"],
            })
            order_item_id += 1
    return pd.DataFrame(rows)


def main() -> None:
    if not PRODUCTS_PATH.exists():
        raise FileNotFoundError(
            f"{PRODUCTS_PATH} not found. Run clean_products.py first."
        )
    products_df = pd.read_csv(PRODUCTS_PATH)

    rng = random.Random(RANDOM_SEED)

    customers_df = generate_customers(rng)
    orders_df = generate_orders(rng, customers_df)
    order_items_df = generate_order_items(rng, orders_df, products_df)

    CUSTOMERS_PATH.parent.mkdir(parents=True, exist_ok=True)
    customers_df.to_csv(CUSTOMERS_PATH, index=False)
    orders_df.to_csv(ORDERS_PATH, index=False)
    order_items_df.to_csv(ORDER_ITEMS_PATH, index=False)

    customers_with_orders = orders_df["customer_id"].nunique()
    customers_without_orders = NUM_CUSTOMERS - customers_with_orders

    print(f"Generated {len(customers_df)} customers ({customers_with_orders} with orders, "
          f"{customers_without_orders} with zero orders).")
    print(f"Generated {len(orders_df)} orders.")
    print(f"Generated {len(order_items_df)} order line items.")
    print(f"Saved: {CUSTOMERS_PATH.relative_to(PROJECT_ROOT)}")
    print(f"Saved: {ORDERS_PATH.relative_to(PROJECT_ROOT)}")
    print(f"Saved: {ORDER_ITEMS_PATH.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
