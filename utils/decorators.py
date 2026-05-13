"""
utils/decorators.py
-------------------
Custom decorators used across the system.
@log_action — logs every CRUD operation with a timestamp.

Author: Member 1 — Models Module Lead (shared utils)
"""

import sys
from datetime import datetime
from functools import wraps


def log_action(action_name: str):
    """
    Decorator factory that logs the action name + timestamp
    every time a CRUD function is called.

    Usage:
        @log_action("ADD PRODUCT")
        def add_product(...): ...
    """
    def decorator(func):
        @wraps(func)  # Preserve the original function's metadata
        def wrapper(*args, **kwargs):
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"\n  📋 [{timestamp}] Action: {action_name}")
            result = func(*args, **kwargs)
            return result
        return wrapper
    return decorator


def require_confirmation(func):
    """
    Decorator that asks the user to confirm before executing
    a destructive operation (like delete).
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        confirm = input("  Are you sure? (y/n): ").strip().lower()
        if confirm == "y":
            return func(*args, **kwargs)
        print("  Operation cancelled.")
        return None
    return wrapper
