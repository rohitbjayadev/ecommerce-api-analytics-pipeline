"""
clean_products.py

Cleans and transforms the raw product JSON into an analysis-ready CSV.

Steps:
    1. Load products from data/raw/products_raw.json.
    2. Rename fields to snake_case.
    3. Drop duplicate product IDs.
    4. Trim whitespace from text fields.
    5. Standardize category text (lowercase, trimmed).
    6. Convert price, discount_percentage, rating, stock to numeric.
    7. Drop rows missing critical fields (id, title, price).
    8. Calculate discounted_price and stock_value.
    9. Save to data/processed/products.csv.

Run from the repository root:
    python python/clean_products.py
"""

import json
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "products_raw.json"
PROCESSED_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "products.csv"

# Maps the API's camelCase field names to snake_case for consistency
# with the rest of the pipeline (SQL, BigQuery, Power BI all read easier
# with snake_case columns).
COLUMN_RENAME_MAP = {
    "id": "product_id",
    "title": "product_name",
    "discountPercentage": "discount_percentage",
}


def load_raw_products() -> pd.DataFrame:
    if not RAW_DATA_PATH.exists():
        raise FileNotFoundError(
            f"{RAW_DATA_PATH} not found. Run fetch_api_data.py first."
        )
    with open(RAW_DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    return pd.DataFrame(data["products"])


def clean_products(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # 1. Rename to snake_case
    df = df.rename(columns=COLUMN_RENAME_MAP)

    # Keep only the columns this project actually analyzes.
    keep_cols = [
        "product_id", "product_name", "category", "brand", "price",
        "discount_percentage", "rating", "stock",
    ]
    keep_cols = [c for c in keep_cols if c in df.columns]
    df = df[keep_cols]

    # 2. Remove duplicate product IDs, keeping the first occurrence
    df = df.drop_duplicates(subset="product_id", keep="first")

    # 3. Trim whitespace on text fields
    for col in ["product_name", "brand"]:
        if col in df.columns:
            df[col] = df[col].astype("string").str.strip()

    # 4. Standardize category: lowercase + trimmed
    if "category" in df.columns:
        df["category"] = df["category"].astype("string").str.strip().str.lower()

    # 5. Convert numeric fields, coercing bad values to NaN so they can be
    # inspected/dropped rather than silently kept as strings.
    numeric_cols = ["price", "discount_percentage", "rating", "stock"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # 6. Validate critical fields: product_id, product_name, and price must
    # be present for a row to be usable downstream.
    critical_cols = [c for c in ["product_id", "product_name", "price"] if c in df.columns]
    before = len(df)
    df = df.dropna(subset=critical_cols)
    dropped = before - len(df)
    if dropped:
        print(f"Dropped {dropped} row(s) missing critical fields.")

    # Fill missing discount_percentage with 0 (no discount) rather than
    # dropping the row, since it's not a critical field.
    if "discount_percentage" in df.columns:
        df["discount_percentage"] = df["discount_percentage"].fillna(0)

    # 7. Derived metrics
    df["discounted_price"] = (
        df["price"] * (1 - df["discount_percentage"] / 100)
    ).round(2)
    df["stock_value"] = (df["discounted_price"] * df["stock"]).round(2)

    df = df.reset_index(drop=True)
    return df


def main() -> None:
    raw_df = load_raw_products()
    print(f"Loaded {len(raw_df)} raw product rows.")

    clean_df = clean_products(raw_df)
    print(f"Cleaned dataset has {len(clean_df)} rows and {len(clean_df.columns)} columns.")

    PROCESSED_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    clean_df.to_csv(PROCESSED_DATA_PATH, index=False)
    print(f"Saved cleaned data to: {PROCESSED_DATA_PATH.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
