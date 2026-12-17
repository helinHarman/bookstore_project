"""Order-dependent test demonstration (BEFORE the fix).

Kept outside tests/ and without the test_ file prefix so it is never part of
the final suite. Run it explicitly from bookstore_project:

    python -m pytest -q -p no:cacheprovider evidence/flaky_demo/flaky_before.py

Both tests share one module-level Bookstore and the same order id, so the
second test only passes when it runs alone (or first).
"""
from bookstore.orders import Bookstore

SHARED_SHOP = Bookstore({"book1": 1})


def test_first_order_consumes_stock():
    SHARED_SHOP.place("order-demo", "book1", 1, 1000)


def test_second_order_depends_on_prior_state():
    SHARED_SHOP.place("order-demo", "book1", 1, 1000)
