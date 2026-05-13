"""
tests/test_store.py
-------------------
Unit tests for the Grocery Store Management System.
Run with: python -m unittest discover tests -v

Covers: model creation, CRUD operations, validation, analytics,
        iterator, generator, tuple constants, and category validation.

Author: All members — QA phase
"""

import sys
import os
import unittest
from unittest.mock import patch

# Make sure imports resolve from the project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from models.product import Product, PerishableProduct, ALLOWED_CATEGORIES
from services.store import StoreManager


def make_manager():
    """Create a StoreManager with no disk I/O."""
    with patch("database.storage.load_products", return_value=[]):
        m = StoreManager()
    m._products = []
    return m


class TestProductModel(unittest.TestCase):
    """Tests for the product domain models."""

    def test_regular_product_creation(self):
        """A regular product should be created with correct attributes."""
        p = Product(2001, "Apple Juice", 2.99, 50, "Beverages")
        self.assertEqual(p.name, "Apple Juice")
        self.assertEqual(p.price, 2.99)
        self.assertEqual(p.quantity, 50)
        self.assertEqual(p.get_type(), "Regular")

    def test_perishable_product_creation(self):
        """A perishable product should know its expiry date."""
        p = PerishableProduct(2002, "Whole Milk", 1.49, 30, "2030-01-01")
        self.assertEqual(p.get_type(), "Perishable")
        self.assertFalse(p.is_expired())

    def test_expired_product(self):
        """A product with a past expiry date should be flagged as expired."""
        p = PerishableProduct(2003, "Old Cheese", 3.00, 5, "2020-01-01")
        self.assertTrue(p.is_expired())

    def test_invalid_price_raises(self):
        """Setting a negative price should raise ValueError."""
        with self.assertRaises(ValueError):
            Product(2004, "Bread", -1.0, 10)

    def test_invalid_name_raises(self):
        """A name with numbers should raise ValueError."""
        with self.assertRaises(ValueError):
            Product(2005, "Bread123", 1.50, 10)

    def test_to_dict_regular(self):
        """to_dict() should return a dict with all required keys."""
        p = Product(2006, "Pasta", 0.99, 100, "Dry Goods")
        d = p.to_dict()
        self.assertIn("id", d)
        self.assertIn("name", d)
        self.assertIn("category", d)
        self.assertEqual(d["type"], "Regular")

    def test_to_dict_perishable(self):
        """Perishable to_dict() should include expiry_date."""
        p = PerishableProduct(2007, "Yogurt", 0.89, 20, "2030-06-15")
        d = p.to_dict()
        self.assertIn("expiry_date", d)
        self.assertEqual(d["type"], "Perishable")

    def test_price_setter(self):
        """Updating price via the setter should work correctly."""
        p = Product(2008, "Rice", 1.20, 200)
        p.price = 1.50
        self.assertEqual(p.price, 1.50)

    def test_quantity_setter_negative(self):
        """Setting negative quantity should raise ValueError."""
        p = Product(2009, "Beans", 0.75, 40)
        with self.assertRaises(ValueError):
            p.quantity = -10

    def test_allowed_categories_is_tuple(self):
        """ALLOWED_CATEGORIES must be a tuple (immutable constant)."""
        self.assertIsInstance(ALLOWED_CATEGORIES, tuple)
        self.assertIn("Beverages", ALLOWED_CATEGORIES)

    def test_invalid_category_defaults_to_general(self):
        """An unrecognised category should silently default to 'General'."""
        p = Product(2010, "Mystery Item", 1.00, 10, "Alien Food")
        self.assertEqual(p.category, "General")


class TestStoreManager(unittest.TestCase):
    """Integration-style tests for StoreManager CRUD operations."""

    def setUp(self):
        """Fresh manager + patched save before every test."""
        self.manager = make_manager()
        self.save_patcher = patch("database.storage.save_products")
        self.save_patcher.start()

    def tearDown(self):
        self.save_patcher.stop()

    def test_add_regular_product(self):
        """Adding a product should increase inventory count by 1."""
        self.manager.add_product("Tomato Soup", 1.25, 60, category="Canned")
        self.assertEqual(len(self.manager.get_all()), 1)

    def test_add_perishable_product(self):
        """Adding a perishable product should return the right type."""
        p = self.manager.add_product("Fresh Eggs", 3.49, 24,
                                     expiry_date="2030-12-31")
        self.assertEqual(p.get_type(), "Perishable")

    def test_get_by_id_found(self):
        """get_by_id should return the correct product."""
        p = self.manager.add_product("Oat Milk", 2.99, 15)
        found = self.manager.get_by_id(p.product_id)
        self.assertIsNotNone(found)
        self.assertEqual(found.name, "Oat Milk")

    def test_get_by_id_not_found(self):
        """get_by_id with unknown ID should return None."""
        result = self.manager.get_by_id(9999)
        self.assertIsNone(result)

    def test_update_product_price(self):
        """Updating price should reflect immediately."""
        p = self.manager.add_product("Olive Oil", 5.99, 8)
        self.manager.update_product(p.product_id, price=6.49)
        updated = self.manager.get_by_id(p.product_id)
        self.assertEqual(updated.price, 6.49)

    def test_delete_product(self):
        """Deleting a product should remove it from the list."""
        p = self.manager.add_product("Chips", 1.99, 100)
        self.manager.delete_product(p.product_id)
        self.assertEqual(len(self.manager.get_all()), 0)

    def test_search_by_name(self):
        """Search should return only matching products."""
        self.manager.add_product("Orange Juice", 2.49, 20)
        self.manager.add_product("Apple Juice", 1.99, 30)
        self.manager.add_product("Mineral Water", 0.99, 50)
        results = self.manager.search_by_name("juice")
        self.assertEqual(len(results), 2)

    def test_total_value(self):
        """Total value should equal sum of price * quantity."""
        self.manager.add_product("Water", 0.50, 100)   # 50.0
        self.manager.add_product("Soda", 1.00, 50)     # 50.0
        self.assertEqual(self.manager.get_total_value(), 100.0)

    def test_low_stock(self):
        """get_low_stock should only return products below threshold."""
        self.manager.add_product("Rare Spice", 4.99, 2)
        self.manager.add_product("Common Salt", 0.50, 200)
        low = self.manager.get_low_stock(threshold=5)
        self.assertTrue(all(p.quantity < 5 for p in low))

    def test_custom_iterator(self):
        """ProductIterator should yield all products in order."""
        self.manager.add_product("Bread", 1.00, 10)
        self.manager.add_product("Butter", 2.00, 5)
        items = list(self.manager.iter_products())
        self.assertEqual(len(items), 2)

    def test_get_stats_returns_dict(self):
        """get_stats should return a dict with expected keys."""
        self.manager.add_product("Cereal", 3.50, 20)
        stats = self.manager.get_stats()
        self.assertIn("total_products", stats)
        self.assertIn("avg_price", stats)
        self.assertIn("total_value", stats)

    def test_delete_nonexistent_returns_false(self):
        """Deleting a non-existent product should return False."""
        result = self.manager.delete_product(1)
        self.assertFalse(result)

    def test_get_expired(self):
        """get_expired should return only truly expired perishables."""
        self.manager.add_product("Old Milk", 1.00, 5, expiry_date="2020-01-01")
        self.manager.add_product("Fresh Cream", 2.00, 5, expiry_date="2030-01-01")
        expired = self.manager.get_expired()
        self.assertEqual(len(expired), 1)
        self.assertEqual(expired[0].name, "Old Milk")


if __name__ == "__main__":
    unittest.main(verbosity=2)
