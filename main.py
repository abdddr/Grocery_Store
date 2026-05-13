"""
main.py
-------
Entry point for the Grocery Store Management System.
Keeps it short — just wires up the CLI and the StoreManager.

Run: python main.py
"""

import sys
import os

# Add project root to path so all package imports resolve correctly
sys.path.insert(0, os.path.dirname(__file__))

from services.store import StoreManager
from utils.validators import (
    get_valid_name, get_valid_price,
    get_valid_quantity, get_valid_date, get_valid_id
)
from database.storage import export_to_csv


def print_menu():
    """Print the main menu."""
    print("\n" + "=" * 45)
    print("   🛒  Grocery Store Management System")
    print("=" * 45)
    print("  1. View all products")
    print("  2. Add regular product")
    print("  3. Add perishable product")
    print("  4. Update product (price / qty)")
    print("  5. Delete product")
    print("  6. Search by name")
    print("  7. View expired products")
    print("  8. View low stock")
    print("  9. Show stats")
    print(" 10. Export to CSV")
    print("  0. Exit")
    print("=" * 45)


def handle_view(manager: StoreManager):
    """Display all products using the custom iterator."""
    products = manager.get_all()
    if not products:
        print("  📭 No products yet.")
        return
    print(f"\n  {'ID':<6} {'Name':<20} {'Price':>7} {'Qty':>5}  Type")
    print("  " + "-" * 50)
    for p in manager.iter_products():   # using custom iterator
        print(f"  {p.product_id:<6} {p.name:<20} ${p.price:>6.2f} {p.quantity:>5}  {p.get_type()}")


def handle_add_regular(manager: StoreManager):
    """Collect input and add a regular product."""
    print("\n  -- Add Regular Product --")
    name = get_valid_name("  Name: ")
    price = get_valid_price("  Price ($): ")
    qty = get_valid_quantity("  Quantity: ")
    category = input("  Category (default: General): ").strip() or "General"
    p = manager.add_product(name, price, qty, category=category)
    print(f"  ✅ Added: {p}")


def handle_add_perishable(manager: StoreManager):
    """Collect input and add a perishable product."""
    print("\n  -- Add Perishable Product --")
    name = get_valid_name("  Name: ")
    price = get_valid_price("  Price ($): ")
    qty = get_valid_quantity("  Quantity: ")
    expiry = get_valid_date("  Expiry date (YYYY-MM-DD): ")
    p = manager.add_product(name, price, qty, expiry_date=expiry)
    print(f"  ✅ Added: {p}")


def handle_update(manager: StoreManager):
    """Update price and/or quantity of an existing product."""
    print("\n  -- Update Product --")
    pid = get_valid_id("  Product ID: ")
    product = manager.get_by_id(pid)
    if not product:
        print("  ❌ Product not found.")
        return
    print(f"  Current: {product}")

    # Use validated helpers so invalid input is caught properly
    update_price = input("  Update price? (y/n): ").strip().lower() == "y"
    new_price = get_valid_price("  New price ($): ") if update_price else None

    update_qty = input("  Update quantity? (y/n): ").strip().lower() == "y"
    new_qty = get_valid_quantity("  New quantity: ") if update_qty else None

    if manager.update_product(pid, price=new_price, quantity=new_qty):
        print("  ✅ Updated successfully.")
    else:
        print("  ❌ Update failed.")


def handle_delete(manager: StoreManager):
    """Delete a product by ID after confirmation."""
    print("\n  -- Delete Product --")
    pid = get_valid_id("  Product ID: ")
    confirm = input("  Are you sure? (y/n): ").strip().lower()
    if confirm != "y":
        print("  Cancelled.")
        return
    if manager.delete_product(pid):
        print("  ✅ Deleted.")
    else:
        print("  ❌ Product not found.")


def handle_search(manager: StoreManager):
    """Search products by name."""
    query = input("\n  Search query: ").strip()
    results = manager.search_by_name(query)
    if results:
        for p in results:
            print(f"  {p}")
    else:
        print("  No matches found.")


def handle_stats(manager: StoreManager):
    """Display inventory statistics."""
    stats = manager.get_stats()
    if not stats:
        print("  No data yet.")
        return
    print("\n  📊 Inventory Stats")
    print("  " + "-" * 30)
    for key, value in stats.items():
        print(f"  {key.replace('_', ' ').capitalize():<20} {value}")


def main():
    """Main entry point — initialises the manager and runs the CLI loop."""
    manager = StoreManager()
    print("  Welcome to the Grocery Store System 🛒")

    actions = {
        "1": lambda: handle_view(manager),
        "2": lambda: handle_add_regular(manager),
        "3": lambda: handle_add_perishable(manager),
        "4": lambda: handle_update(manager),
        "5": lambda: handle_delete(manager),
        "6": lambda: handle_search(manager),
        "7": lambda: (
            [print(f"  {p}") for p in manager.get_expired()]
            if manager.get_expired()
            else print("  No expired items.")
        ),
        "8": lambda: (
            [print(f"  {p}") for p in manager.get_low_stock()]
            if manager.get_low_stock()
            else print("  All stock levels OK.")
        ),
        "9": lambda: handle_stats(manager),
        "10": lambda: export_to_csv(manager.get_all()),
    }

    while True:
        print_menu()
        choice = input("  Choose an option: ").strip()

        if choice == "0":
            print("\n  Goodbye! 👋\n")
            sys.exit(0)
        elif choice in actions:
            try:
                actions[choice]()
            except Exception as e:
                print(f"  ❌ Error: {e}")
        else:
            print("  ⚠  Invalid option, try again.")


if __name__ == "__main__":
    main()
