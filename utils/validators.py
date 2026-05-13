"""
utils/validators.py
-------------------
Input validation using the `re` module.
All user input passes through here before hitting business logic.

Author: Member 3 — Services Module Lead (shared utils)
"""

import re
import sys


def get_valid_name(prompt: str = "Product name: ") -> str:
    """Keep asking until we get a name with only letters/spaces/hyphens."""
    while True:
        value = input(prompt).strip()
        if re.match(r"^[A-Za-z\s\-]+$", value):
            return value
        print("  ⚠  Name can only contain letters, spaces, or hyphens. Try again.")


def get_valid_price(prompt: str = "Price ($): ") -> float:
    """Keep asking until we get a non-negative number."""
    while True:
        value = input(prompt).strip()
        # Regex: optional digits, optional dot + digits
        if re.match(r"^\d+(\.\d{1,2})?$", value):
            return float(value)
        print("  ⚠  Enter a valid price like 1.99 or 5. Try again.")


def get_valid_quantity(prompt: str = "Quantity: ") -> int:
    """Keep asking until we get a non-negative integer."""
    while True:
        value = input(prompt).strip()
        if re.match(r"^\d+$", value):
            return int(value)
        print("  ⚠  Quantity must be a whole number. Try again.")


def get_valid_date(prompt: str = "Expiry date (YYYY-MM-DD): ") -> str:
    """Validate date format with regex."""
    while True:
        value = input(prompt).strip()
        if re.match(r"^\d{4}-\d{2}-\d{2}$", value):
            return value
        print("  ⚠  Use the format YYYY-MM-DD (e.g. 2025-12-31). Try again.")


def get_valid_id(prompt: str = "Product ID: ") -> int:
    """Make sure the ID is a 4-digit number."""
    while True:
        value = input(prompt).strip()
        if re.match(r"^\d+$", value):
            return int(value)
        print("  ⚠  ID must be a number. Try again.")
