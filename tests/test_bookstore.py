import pytest
from bookstore.pricing import discount_rate, shipping_fee, order_total
from bookstore.orders import Bookstore

# TESTS OF pricing.py
# discount_rate function TESTS

def test_negative_subtotal_raises():
    with pytest.raises(ValueError):
        discount_rate(-1, False, False)

def test_discount_rate_premium_and_subtotal_over_10000():
    assert discount_rate(10001, True, False) == 15

def test_discount_rate_premium():
    assert discount_rate(9999, True, False) == 10

def test_discount_rate_coupon():
    assert discount_rate(9999, False, True) == 5

def test_discount_rate_none():
    assert discount_rate(9999, False, False) == 0

# shipping_fee function TESTS

def test_shipping_fee_negative_subtotal():
    with pytest.raises(ValueError):
        shipping_fee(-1, False, False)

def test_shipping_fee_subtotal_over_15000():
    assert shipping_fee(15000, False, False) == 0

def test_shipping_fee_premium():
    assert shipping_fee(10000, True, False) == 500

def test_shipping_fee_express():
    assert shipping_fee(10000, False, True) == 1500

def test_shipping_fee_standard():
    assert shipping_fee(10000, False, False) == 1000

# order_total function TESTS

def test_order_total():
    assert order_total(10000, True, False, False) == 9000
    assert order_total(10000, False, True, False) == 10500
    assert order_total(10000, False, False, True) == 11500
    assert order_total(10000, False, False, False) == 11000


# TESTS OF orders.py
# place function TESTS

def test_orders_place_is_valid_order():
    shop = Bookstore({"book1": 5})
    total = shop.place("order1", "book1", 2, 1000, premium=True)
    assert total == 2300
    assert shop.stock["book1"] == 3
    assert shop.orders["order1"] == {
        "sku": "book1",
        "quantity": 2,
        "total": 2300,
        "status": "PLACED",
    }

def test_orders_place_exact_stock():
    shop = Bookstore({"book1": 5})
    total = shop.place("order1", "book1", 5, 1000)
    assert total == 6000
    assert shop.stock["book1"] == 0
    assert shop.orders["order1"]["status"] == "PLACED"

def test_orders_place_insufficient_stock():
    shop = Bookstore({"book1": 5})
    with pytest.raises(ValueError):
        shop.place("order1", "book1", 6, 1000)
    assert shop.stock["book1"] == 5
    assert "order1" not in shop.orders

def test_orders_place_duplicate_order_id():
    shop = Bookstore({"book1": 5})
    shop.place("order1", "book1", 1, 1000)
    with pytest.raises(ValueError):
        shop.place("order1", "book1", 1, 1000)
    assert shop.stock["book1"] == 4

def test_orders_place_unknown_sku():
    shop = Bookstore({"book1": 5})
    with pytest.raises(ValueError):
        shop.place("order1", "unknown_sku", 1, 1000)
    assert shop.stock["book1"] == 5

def test_orders_place_invalid_quantity_or_price():
    shop = Bookstore({"book1": 5})
    with pytest.raises(ValueError):
        shop.place("order1", "book1", 0, 1000)
    assert shop.stock["book1"] == 5

    with pytest.raises(ValueError):
        shop.place("order2", "book1", 1, 0)
    assert shop.stock["book1"] == 5

def test_orders_place():
    bookstore = Bookstore({"book1": 10, "book2": 5})
    total = bookstore.place("order1", "book1", 2, 1000, premium=True)
    assert total == 2300
    assert bookstore.stock["book1"] == 8

# ship function TESTS

def test_orders_ship_placed_order():
    shop = Bookstore({"book1": 5})
    shop.place("order1", "book1", 1, 1000)
    shop.ship("order1")
    assert shop.orders["order1"]["status"] == "SHIPPED"
    assert shop.stock["book1"] == 4

def test_orders_ship_non_placed_order():
    shop = Bookstore({"book1": 5})
    shop.place("order1", "book1", 1, 1000)
    shop.ship("order1")
    with pytest.raises(ValueError):
        shop.ship("order1")
    assert shop.orders["order1"]["status"] == "SHIPPED"

    shop.place("order2", "book1", 1, 1000)
    shop.cancel("order2")
    with pytest.raises(ValueError):
        shop.ship("order2")
    assert shop.orders["order2"]["status"] == "CANCELLED"

# cancel function TESTS

def test_cancel_placed_order_restores_stock():
    shop = Bookstore({"book1": 5})
    shop.place("order1", "book1", 2, 1000)
    shop.cancel("order1")
    assert shop.orders["order1"]["status"] == "CANCELLED"
    assert shop.stock["book1"] == 5


def test_cancel_shipped_order_raises():
    shop = Bookstore({"book1": 5})
    shop.place("order1", "book1", 2, 1000)
    shop.ship("order1")
    with pytest.raises(ValueError):
        shop.cancel("order1")
    assert shop.orders["order1"]["status"] == "SHIPPED"
    assert shop.stock["book1"] == 3


def test_cancel_already_cancelled_order_raises():
    shop = Bookstore({"book1": 5})
    shop.place("order1", "book1", 2, 1000)
    shop.cancel("order1")
    with pytest.raises(ValueError):
        shop.cancel("order1")
    assert shop.orders["order1"]["status"] == "CANCELLED"
    assert shop.stock["book1"] == 5


def test_ship_and_cancel_unknown_order_raises_key_error():
    shop = Bookstore({"book1": 5})
    with pytest.raises(KeyError):
        shop.ship("unknown_order")

    with pytest.raises(KeyError):
        shop.cancel("unknown_order")

# After mutation necessary tests

def test_zero_subtotal_is_valid():
    assert discount_rate(0, False, False) == 0