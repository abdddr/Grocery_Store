"""
database/storage.py
-------------------
Handles all file I/O for the Grocery Store system.
Uses JSON for persistence and CSV for export reports.

Author: Member 2 — Database Module Lead
"""

import json
import csv
import os
from models.product import Product, PerishableProduct


# Where we store data
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
JSON_FILE = os.path.join(DATA_DIR, "products.json")
CSV_FILE = os.path.join(DATA_DIR, "products_export.csv")


def _ensure_data_dir():
    """Make sure the /data folder exists before reading/writing."""
    os.makedirs(DATA_DIR, exist_ok=True)


def load_products() -> list:
    """
    Load all products from the JSON file.
    Returns a list of Product / PerishableProduct objects.
    """
    _ensure_data_dir()

    if not os.path.exists(JSON_FILE):
        return []  # First run — nothing saved yet

    with open(JSON_FILE, "r", encoding="utf-8") as f:
        raw = json.load(f)

    products = []
    for item in raw:
        if item.get("type") == "Perishable":
            p = PerishableProduct(
                item["id"], item["name"], item["price"],
                item["quantity"], item["expiry_date"]
            )
        else:
            p = Product(
                item["id"], item["name"], item["price"],
                item["quantity"], item.get("category", "General")
            )
        products.append(p)

    return products


def save_products(products: list):
    """
    Serialize and save all products to the JSON file.
    Called after every Create / Update / Delete operation.
    """
    _ensure_data_dir()

    data = [p.to_dict() for p in products]
    with open(JSON_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


def export_to_csv(products: list):
    """Export current inventory to a CSV file (great for reports)."""
    _ensure_data_dir()

    if not products:
        print("Nothing to export.")
        return

    # Use the keys from the first item as column headers
    fieldnames = list(products[0].to_dict().keys())

    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows([p.to_dict() for p in products])

    print(f"✅ Exported {len(products)} products to {CSV_FILE}")
