"""
validate_data.py

Runs a set of data-quality checks across the four processed relational
tables and prints a readable PASSED/FAILED report. This is the final
quality gate before the data would be loaded into BigQuery.

Checks:
    - product_id is unique and non-null
    - price >= 0
    - discount_percentage between 0 and 100
    - rating within the valid 0-5 source range
    - stock >= 0
    - quantity > 0
    - order_id is non-null
    - order_items.product_id references an existing product
    - order_items.order_id references an existing order
    - orders.customer_id references an existing customer

Run from the repository root (after the earlier pipeline steps):
    python python/validate_data.py
"""

from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

PRODUCTS_PATH = PROCESSED_DIR / "products.csv"
CUSTOMERS_PATH = PROCESSED_DIR / "customers.csv"
ORDERS_PATH = PROCESSED_DIR / "orders.csv"
ORDER_ITEMS_PATH = PROCESSED_DIR / "order_items.csv"

results = []  # list of (check_name, passed: bool, detail: str)


def check(name: str, condition: bool, detail: str = "") -> None:
    results.append((name, condition, detail))


def load_tables():
    for path in [PRODUCTS_PATH, CUSTOMERS_PATH, ORDERS_PATH, ORDER_ITEMS_PATH]:
        if not path.exists():
            raise FileNotFoundError(f"{path} not found. Run the earlier pipeline steps first.")
    products = pd.read_csv(PRODUCTS_PATH)
    customers = pd.read_csv(CUSTOMERS_PATH)
    orders = pd.read_csv(ORDERS_PATH)
    order_items = pd.read_csv(ORDER_ITEMS_PATH)
    return products, customers, orders, order_items


def run_checks(products, customers, orders, order_items) -> None:
    # product_id unique and non-null
    check(
        "products.product_id is non-null",
        products["product_id"].isnull().sum() == 0,
        f"{products['product_id'].isnull().sum()} null value(s)",
    )
    check(
        "products.product_id is unique",
        products["product_id"].duplicated().sum() == 0,
        f"{products['product_id'].duplicated().sum()} duplicate id(s)",
    )

    # price >= 0
    check(
        "products.price >= 0",
        (products["price"] < 0).sum() == 0,
        f"{(products['price'] < 0).sum()} negative price row(s)",
    )

    # discount_percentage between 0 and 100
    check(
        "products.discount_percentage between 0 and 100",
        products["discount_percentage"].between(0, 100).all(),
        f"{(~products['discount_percentage'].between(0, 100)).sum()} out-of-range row(s)",
    )

    # rating within valid source range (DummyJSON ratings are 0-5)
    check(
        "products.rating within 0-5",
        products["rating"].between(0, 5).all(),
        f"{(~products['rating'].between(0, 5)).sum()} out-of-range row(s)",
    )

    # stock >= 0
    check(
        "products.stock >= 0",
        (products["stock"] < 0).sum() == 0,
        f"{(products['stock'] < 0).sum()} negative stock row(s)",
    )

    # quantity > 0
    check(
        "order_items.quantity > 0",
        (order_items["quantity"] > 0).all(),
        f"{(order_items['quantity'] <= 0).sum()} non-positive quantity row(s)",
    )

    # order_id non-null
    check(
        "orders.order_id is non-null",
        orders["order_id"].isnull().sum() == 0,
        f"{orders['order_id'].isnull().sum()} null value(s)",
    )

    # Foreign key: orders.customer_id -> customers.customer_id
    valid_customer_ids = set(customers["customer_id"])
    bad_order_customers = (~orders["customer_id"].isin(valid_customer_ids)).sum()
    check(
        "orders.customer_id references a valid customer",
        bad_order_customers == 0,
        f"{bad_order_customers} orphaned row(s)",
    )

    # Foreign key: order_items.order_id -> orders.order_id
    valid_order_ids = set(orders["order_id"])
    bad_item_orders = (~order_items["order_id"].isin(valid_order_ids)).sum()
    check(
        "order_items.order_id references a valid order",
        bad_item_orders == 0,
        f"{bad_item_orders} orphaned row(s)",
    )

    # Foreign key: order_items.product_id -> products.product_id
    valid_product_ids = set(products["product_id"])
    bad_item_products = (~order_items["product_id"].isin(valid_product_ids)).sum()
    check(
        "order_items.product_id references a valid product",
        bad_item_products == 0,
        f"{bad_item_products} orphaned row(s)",
    )


def print_report() -> bool:
    print("\n" + "=" * 60)
    print("DATA VALIDATION REPORT")
    print("=" * 60)
    all_passed = True
    for name, passed, detail in results:
        status = "PASSED" if passed else "FAILED"
        if not passed:
            all_passed = False
        line = f"[{status}] {name}"
        if detail and not passed:
            line += f" -- {detail}"
        print(line)

    print("-" * 60)
    if all_passed:
        print("RESULT: ALL CHECKS PASSED")
    else:
        failed_count = sum(1 for _, passed, _ in results if not passed)
        print(f"RESULT: {failed_count} CHECK(S) FAILED")
    print("=" * 60 + "\n")
    return all_passed


def main() -> None:
    products, customers, orders, order_items = load_tables()
    run_checks(products, customers, orders, order_items)
    all_passed = print_report()
    if not all_passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
