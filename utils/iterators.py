"""
utils/iterators.py
------------------
Custom iterator and generator for the Grocery Store system.

ProductIterator — iterates products one by one (great for big inventories).
low_stock_generator — yields low-stock items lazily.

Author: Member 2 — Database Module Lead (shared utils)
"""


class ProductIterator:
    """
    Custom iterator that walks through a list of products.
    Demonstrates the iterator protocol: __iter__ + __next__.
    """

    def __init__(self, products: list):
        self._products = products
        self._index = 0

    def __iter__(self):
        # Reset index so the iterator is reusable
        self._index = 0
        return self

    def __next__(self):
        if self._index >= len(self._products):
            raise StopIteration
        product = self._products[self._index]
        self._index += 1
        return product


def low_stock_generator(products: list, threshold: int = 5):
    """
    Generator that lazily yields products below the stock threshold.
    Memory-efficient alternative to building a full filtered list.
    """
    for product in products:
        if product.quantity < threshold:
            yield product


def paginate_products(products: list, page_size: int = 5):
    """
    Generator that yields products in pages (chunks).
    Useful when inventory grows large.
    """
    for i in range(0, len(products), page_size):
        yield products[i:i + page_size]
