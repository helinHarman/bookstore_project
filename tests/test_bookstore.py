import pytest
from bookstore.pricing import discount_rate, shipping_fee, order_total
from bookstore.orders import Bookstore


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


def test_order_total():
    assert order_total(10000, True, False, False) == 9000
    assert order_total(10000, False, True, False) == 10500
    assert order_total(10000, False, False, True) == 11500
    assert order_total(10000, False, False, False) == 11000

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


def test_zero_subtotal_is_valid():
    assert discount_rate(0, False, False) == 0


def test_shipping_fee_zero_subtotal_is_valid():
    assert shipping_fee(0, False, False) == 1000


def test_order_total_zero_subtotal():
    assert order_total(0, False, False, False) == 1000


@pytest.mark.parametrize("func, args", [
    (discount_rate, (-100, True, True)),
    (shipping_fee, (-100, True, True)),
    (order_total, (-1, False, False, False)),
])
def test_negative_subtotal_rejected_everywhere(func, args):
    with pytest.raises(ValueError):
        func(*args)


@pytest.mark.parametrize("subtotal, expected", [(9999, 10), (10000, 15), (14999, 15)])
def test_discount_rate_premium_threshold_boundaries(subtotal, expected):
    assert discount_rate(subtotal, True, False) == expected


@pytest.mark.parametrize("subtotal, expected", [(10000, 15), (9999, 10)])
def test_premium_and_coupon_do_not_stack(subtotal, expected):
    assert discount_rate(subtotal, True, True) == expected


@pytest.mark.parametrize("coupon, expected", [(True, 5), (False, 0)])
def test_non_premium_rate_independent_of_threshold(coupon, expected):
    assert discount_rate(10000, False, coupon) == expected
    assert discount_rate(1, False, coupon) == expected



@pytest.mark.parametrize("subtotal, premium, express, expected", [
    (14999, False, False, 1000),
    (15000, True, True, 0),
    (15000, False, True, 0),
    (15001, False, False, 0),
    (20000, True, False, 0),
])
def test_shipping_fee_free_shipping_boundaries(subtotal, premium, express, expected):
    assert shipping_fee(subtotal, premium, express) == expected


def test_shipping_fee_premium_with_express():
    assert shipping_fee(10000, True, True) == 500



def test_order_total_shipping_based_on_original_subtotal():
    assert order_total(15000, True, False, False) == 12750
    assert order_total(15000, False, True, True) == 14250


def test_order_total_discount_rounded_down():
    assert order_total(10001, True, False, False) == 9001
    assert order_total(999, False, True, False) == 1950



@pytest.mark.parametrize("quantity, unit_price", [(-1, 1000), (1, -100)])
def test_orders_place_negative_quantity_or_price(quantity, unit_price):
    shop = Bookstore({"book1": 5})
    with pytest.raises(ValueError):
        shop.place("order1", "book1", quantity, unit_price)
    assert shop.stock["book1"] == 5
    assert shop.orders == {}


def test_orders_place_invalid_orders_leave_orders_unchanged():
    shop = Bookstore({"book1": 5})
    shop.place("order1", "book1", 1, 1000)
    before = dict(shop.orders["order1"])
    with pytest.raises(ValueError):
        shop.place("order1", "book1", 2, 500)        
    with pytest.raises(ValueError):
        shop.place("order2", "missing", 1, 1000)     
    assert shop.orders == {"order1": before}
    assert shop.stock == {"book1": 4}



def test_orders_place_minimum_valid_values():
    shop = Bookstore({"book1": 5})
    total = shop.place("order1", "book1", 1, 1)
    assert total == 1001                  
    assert shop.orders["order1"]["total"] == 1001
    shop.place("order2", "book1", 3, 1)   
    assert shop.stock["book1"] == 1



def test_orders_place_on_zero_initial_stock():
    shop = Bookstore({"book1": 0})
    with pytest.raises(ValueError):
        shop.place("order1", "book1", 1, 1000)
    assert shop.stock["book1"] == 0
    assert shop.orders == {}
