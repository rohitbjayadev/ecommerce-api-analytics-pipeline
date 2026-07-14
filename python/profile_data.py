"""
profile_data.py

Loads the raw product JSON and prints a data-profiling report:
row count, columns, dtypes, missing values, duplicate IDs, unique
categories, price/rating ranges, and invalid numeric values.

This step happens BEFORE cleaning, so the numbers here describe the raw,
untouched data straight from the API.

Run from the repository root:
    python python/profile_data.py
"""

import json
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "products_raw.json"


def load_raw_products() -> pd.DataFrame:
    if not RAW_DATA_PATH.exists():
        raise FileNotFoundError(
            f"{RAW_DATA_PATH} not found. Run fetch_api_data.py first."
        )
    with open(RAW_DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    return pd.DataFrame(data["products"])


def print_section(title: str) -> None:
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def profile(df: pd.DataFrame) -> None:
    print_section("ROW COUNT & COLUMNS")
    print(f"Rows: {len(df)}")
    print(f"Columns ({len(df.columns)}): {list(df.columns)}")

    print_section("DATA TYPES")
    print(df.dtypes)

    print_section("MISSING VALUES PER COLUMN")
    missing = df.isnull().sum()
    print(missing[missing > 0] if missing.sum() > 0 else "No missing values found.")

    print_section("DUPLICATE PRODUCT IDs")
    if "id" in df.columns:
        dup_count = df["id"].duplicated().sum()
        print(f"Duplicate id values: {dup_count}")
    else:
        print("No 'id' column present.")

    print_section("UNIQUE CATEGORIES")
    if "category" in df.columns:
        categories = sorted(df["category"].dropna().unique().tolist())
        print(f"Category count: {len(categories)}")
        print(categories)
    else:
        print("No 'category' column present.")

    print_section("PRICE RANGE")
    if "price" in df.columns:
        prices = pd.to_numeric(df["price"], errors="coerce")
        print(f"Min price: {prices.min()}")
        print(f"Max price: {prices.max()}")
        invalid_prices = prices.isna().sum()
        print(f"Non-numeric / invalid price values: {invalid_prices}")
    else:
        print("No 'price' column present.")

    print_section("RATING RANGE")
    if "rating" in df.columns:
        ratings = pd.to_numeric(df["rating"], errors="coerce")
        print(f"Min rating: {ratings.min()}")
        print(f"Max rating: {ratings.max()}")
        invalid_ratings = ratings.isna().sum()
        print(f"Non-numeric / invalid rating values: {invalid_ratings}")
    else:
        print("No 'rating' column present.")

    print_section("INVALID NUMERIC VALUES (negative price/stock, out-of-range rating)")
    issues = []
    if "price" in df.columns:
        neg_price = (pd.to_numeric(df["price"], errors="coerce") < 0).sum()
        issues.append(f"Negative price rows: {neg_price}")
    if "stock" in df.columns:
        neg_stock = (pd.to_numeric(df["stock"], errors="coerce") < 0).sum()
        issues.append(f"Negative stock rows: {neg_stock}")
    if "rating" in df.columns:
        r = pd.to_numeric(df["rating"], errors="coerce")
        out_of_range = ((r < 0) | (r > 5)).sum()
        issues.append(f"Rating outside 0-5 range: {out_of_range}")
    for line in issues:
        print(line)


def main() -> None:
    df = load_raw_products()
    profile(df)
    print("\nProfiling complete.\n")


if __name__ == "__main__":
    main()
