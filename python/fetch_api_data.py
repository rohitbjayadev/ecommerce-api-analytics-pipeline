"""
fetch_api_data.py

Fetches product data from the public DummyJSON Products API and saves the
raw, unmodified JSON response to data/raw/products_raw.json.

DummyJSON returns a maximum of 30 products per request by default, so we
request limit=0 to ask the API for the full catalog (194 products at the
time this project was built) in a single call.

Run from the repository root:
    python python/fetch_api_data.py
"""

import json
import sys
from pathlib import Path

import requests

# API endpoint. limit=0 tells DummyJSON to return every product instead of
# the default page size of 30.
API_URL = "https://dummyjson.com/products?limit=0"
TIMEOUT_SECONDS = 15

# Paths are built relative to this file so the script works no matter where
# it is called from, as long as the repo structure is intact.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "products_raw.json"


def fetch_products() -> dict:
    """Send a GET request to the DummyJSON products API and return parsed JSON."""
    try:
        response = requests.get(API_URL, timeout=TIMEOUT_SECONDS)
        response.raise_for_status()  # raises HTTPError for 4xx/5xx responses
    except requests.exceptions.Timeout:
        print(f"ERROR: Request timed out after {TIMEOUT_SECONDS} seconds.")
        sys.exit(1)
    except requests.exceptions.ConnectionError:
        print("ERROR: Could not connect to the API. Check your internet connection.")
        sys.exit(1)
    except requests.exceptions.HTTPError as err:
        print(f"ERROR: API returned an HTTP error: {err}")
        sys.exit(1)
    except requests.exceptions.RequestException as err:
        print(f"ERROR: Request failed: {err}")
        sys.exit(1)

    try:
        data = response.json()
    except json.JSONDecodeError:
        print("ERROR: API response was not valid JSON.")
        sys.exit(1)

    return data, response.status_code


def save_raw_json(data: dict) -> None:
    """Save the raw API response to disk without modifying its structure."""
    RAW_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(RAW_DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def main() -> None:
    print(f"Requesting product data from: {API_URL}")
    data, status_code = fetch_products()

    products = data.get("products", [])
    save_raw_json(data)

    print(f"API status code: {status_code}")
    print(f"Products fetched: {len(products)}")
    print(f"Raw JSON saved to: {RAW_DATA_PATH.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
