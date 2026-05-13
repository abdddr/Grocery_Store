"""
services/store.py
-----------------
The brain of the system.
StoreManager handles all CRUD operations and uses functional
tools (map, filter, lambda) for data queries.

Author: Member 3 — Services Module Lead
"""

import math
import random
from functools import reduce
from models.product import Product, PerishableProduct
from database.storage import load_products, save_products
from utils.decorators import log_action
from utils.iterators import ProductIterator


class StoreManager:
    """
    Manages the grocery store's product inventory.
    Association: StoreManager ↔ list[BaseProduct]
    """

    def __init__(self):
        # Load existing products from disk on startup
        self._products: list = load_products()

    # -------------------------------------------------------
    # CRUD — Create
    # -------------------------------------------------------

    @log_action("ADD PRODUCT")
    def add_product(self, name: str, price: float, quantity: int,
                    category: str = "General", expiry_date: str = None) -> Product:
        """
        Create a new product and save it.
        If expiry_date is provided → PerishableProduct, else → regular Product.
        """
        new_id = self._generate_id()

        if expiry_date:
            product = PerishableProduct(new_id, name, price, quantity, expiry_date)
        else:
            product = Product(new_id, name, price, quantity, category)

        self._products.append(product)
        save_products(self._products)
        return product

    # -------------------------------------------------------
    # CRUD — Read
    # -------------------------------------------------------

    def get_all(self) -> list:
        """Return all products."""
        return self._products

    def get_by_id(self, product_id: int):
        """Find a single product by ID. Returns None if not found."""
        # Using next() + generator expression — clean and Pythonic
        return next((p for p in self._products if p.product_id == product_id), None)

    def search_by_name(self, query: str) -> list:
        """Filter products whose name contains the query string (case-insensitive)."""
        return list(filter(
            lambda p: query.lower() in p.name.lower(),
            self._products
        ))

    def get_by_category(self, category: str) -> list:
        """Filter regular products by category using lambda + filter."""
        return list(filter(
            lambda p: hasattr(p, "category") and p.category.lower() == category.lower(),
            self._products
        ))

    def get_expired(self) -> list:
        """Return all perishable products that have expired."""
        return list(filter(
            lambda p: hasattr(p, "is_expired") and p.is_expired(),
            self._products
        ))

    # -------------------------------------------------------
    # CRUD — Update
    # -------------------------------------------------------

    @log_action("UPDATE PRODUCT")
    def update_product(self, product_id: int, price: float = None,
                       quantity: int = None) -> bool:
        """Update price and/or quantity of a product by ID."""
        product = self.get_by_id(product_id)
        if not product:
            return False

        if price is not None:
            product.price = price
        if quantity is not None:
            product.quantity = quantity

        save_products(self._products)
        return True

    # -------------------------------------------------------
    # CRUD — Delete
    # -------------------------------------------------------

    @log_action("DELETE PRODUCT")
    def delete_product(self, product_id: int) -> bool:
        """Remove a product from inventory by ID."""
        product = self.get_by_id(product_id)
        if not product:
            return False

        self._products.remove(product)
        save_products(self._products)
        return True

    # -------------------------------------------------------
    # Analytics — functional tools shine here
    # -------------------------------------------------------

    def get_total_value(self) -> float:
        """
        Calculate total inventory value using reduce + lambda.
        value = sum(price * quantity) for all products
        """
        if not self._products:
            return 0.0
        total = reduce(
            lambda acc, p: acc + (p.price * p.quantity),
            self._products, 0.0
        )
        return round(total, 2)

    def get_names_uppercase(self) -> list:
        """Return all product names in uppercase using map + lambda."""
        return list(map(lambda p: p.name.upper(), self._products))

    def get_low_stock(self, threshold: int = 5) -> list:
        """Return products with quantity below the given threshold."""
        return list(filter(lambda p: p.quantity < threshold, self._products))

    def get_stats(self) -> dict:
        """Return basic inventory statistics (uses math module)."""
        if not self._products:
            return {}

        prices = [p.price for p in self._products]
        return {
            "total_products": len(self._products),
            "total_value": self.get_total_value(),
            "avg_price": round(sum(prices) / len(prices), 2),
            "max_price": max(prices),
            "min_price": min(prices),
            # math.floor just to show we use the math module :)
            "floor_avg": math.floor(sum(prices) / len(prices)),
        }

    def iter_products(self):
        """Return a custom iterator for large data processing."""
        return ProductIterator(self._products)

    # -------------------------------------------------------
    # Helper
    # -------------------------------------------------------

    def _generate_id(self) -> int:
        """Generate a unique product ID (random 4-digit, collision-safe)."""
        existing_ids = {p.product_id for p in self._products}
        while True:
            new_id = random.randint(1000, 9999)
            if new_id not in existing_ids:
                return new_id
