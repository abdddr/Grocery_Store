"""
models/product.py
-----------------
Domain entities for the Grocery Store system.

Class hierarchy:
    BaseProduct  (abstract base using ABC)
        ├── Product        (regular item)
        └── PerishableProduct  (item with expiry date)

Author: Member 1 — Models Module Lead
"""

import re
from abc import ABC, abstractmethod
from datetime import date

# Allowed categories stored as a tuple (immutable constant)
ALLOWED_CATEGORIES: tuple = (
    "Beverages", "Dairy", "Canned", "Dry Goods",
    "Produce", "Meat", "Bakery", "General"
)


class BaseProduct(ABC):
    """
    Abstract base class for all products in the store.
    Defines shared attributes and enforces encapsulation.
    Subclasses must implement get_type().
    """

    # Keep track of all created IDs (set — no duplicates)
    _used_ids: set = set()

    def __init__(self, product_id: int, name: str, price: float, quantity: int):
        self._id = product_id
        self._name = self._validate_name(name)
        self._price = self._validate_price(price)
        self._quantity = quantity
        BaseProduct._used_ids.add(product_id)

    # --- Validation helpers ---

    @staticmethod
    def _validate_name(name: str) -> str:
        """Name must contain only letters, spaces, or hyphens."""
        if not re.match(r"^[A-Za-z\s\-]+$", name.strip()):
            raise ValueError(f"Invalid product name: '{name}'")
        return name.strip().title()

    @staticmethod
    def _validate_price(price: float) -> float:
        """Price must be non-negative."""
        if price < 0:
            raise ValueError("Price cannot be negative.")
        return round(price, 2)

    # --- Getters / Setters (encapsulation) ---

    @property
    def product_id(self):
        return self._id

    @property
    def name(self):
        return self._name

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value: float):
        self._price = self._validate_price(value)

    @property
    def quantity(self):
        return self._quantity

    @quantity.setter
    def quantity(self, value: int):
        if value < 0:
            raise ValueError("Quantity cannot be negative.")
        self._quantity = value

    # --- Abstract polymorphic method (must be implemented by subclasses) ---

    @abstractmethod
    def get_type(self) -> str:
        """Return a string label for the product type."""

    def to_dict(self) -> dict:
        """Serialize product to a dictionary for JSON storage."""
        return {
            "id": self._id,
            "name": self._name,
            "price": self._price,
            "quantity": self._quantity,
            "type": self.get_type(),
        }

    def __str__(self):
        return (
            f"[{self.get_type()}] #{self._id} | {self._name} "
            f"| ${self._price:.2f} | Qty: {self._quantity}"
        )

    def __repr__(self):
        return f"BaseProduct(id={self._id}, name={self._name!r})"


class Product(BaseProduct):
    """
    Standard grocery product (canned goods, snacks, drinks, etc.).
    Inherits everything from BaseProduct.
    """

    def __init__(self, product_id: int, name: str, price: float,
                 quantity: int, category: str = "General"):
        super().__init__(product_id, name, price, quantity)
        # Validate category against the allowed tuple of categories
        self._category = category if category in ALLOWED_CATEGORIES else "General"

    @property
    def category(self):
        return self._category

    def get_type(self) -> str:
        return "Regular"

    def to_dict(self) -> dict:
        d = super().to_dict()
        d["category"] = self._category
        return d

    def __str__(self):
        return super().__str__() + f" | Category: {self._category}"


class PerishableProduct(BaseProduct):
    """
    Perishable grocery item (dairy, meat, produce).
    Adds an expiry date and checks if the item is still fresh.
    """

    def __init__(self, product_id: int, name: str, price: float,
                 quantity: int, expiry_date: str):
        super().__init__(product_id, name, price, quantity)
        # expiry_date expected as 'YYYY-MM-DD'
        self._expiry_date = date.fromisoformat(expiry_date)

    @property
    def expiry_date(self):
        return self._expiry_date

    def is_expired(self) -> bool:
        """Returns True if the product is past its expiry date."""
        return date.today() > self._expiry_date

    def get_type(self) -> str:
        return "Perishable"

    def to_dict(self) -> dict:
        d = super().to_dict()
        d["expiry_date"] = self._expiry_date.isoformat()
        return d

    def __str__(self):
        status = "⚠ EXPIRED" if self.is_expired() else f"Exp: {self._expiry_date}"
        return super().__str__() + f" | {status}"
