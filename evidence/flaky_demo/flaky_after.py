"""Order-dependent test demonstration (AFTER the fix).

Each test builds its own Bookstore (no shared mutable state) and uses a
unique order id, so the result no longer depends on execution order.

    python -m pytest -q -p no:cacheprovider evidence/flaky_demo/flaky_after.py
"""
from uuid import uuid4

import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    return Bookstore({"book1": 1})


def test_first_order_consumes_stock(shop):
    shop.place(f"order-{uuid4()}", "book1", 1, 1000)
    assert shop.stock["book1"] == 0


def test_second_order_depends_on_prior_state(shop):
    shop.place(f"order-{uuid4()}", "book1", 1, 1000)
    assert shop.stock["book1"] == 0
