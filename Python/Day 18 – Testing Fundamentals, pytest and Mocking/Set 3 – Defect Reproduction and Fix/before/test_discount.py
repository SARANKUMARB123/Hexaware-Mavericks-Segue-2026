from decimal import Decimal
import pytest
from discount import final_price, used_orders


@pytest.fixture(autouse=True)
def reset_state():
    used_orders.clear()
    yield
    used_orders.clear()


def test_coupon_and_loyalty_regression():
    assert final_price('A', 1000, 10, 5) == Decimal('850.00')


@pytest.mark.parametrize('coupon,loyalty,expected', [
    (0, 0, '1000.00'), (10, 0, '900.00'), (0, 5, '950.00'),
    (29, 0, '710.00'), (30, 0, '700.00'), (31, 0, '700.00'),
    (20, 9, '710.00'), (20, 10, '700.00'), (20, 11, '700.00'),
])
def test_discount_boundaries(coupon, loyalty, expected):
    assert final_price('A', 1000, coupon, loyalty) == Decimal(expected)


@pytest.mark.parametrize('amount,coupon,loyalty', [
    (-1, 0, 0), (100, -1, 0), (100, 101, 0),
    (100, 0, -1), (100, 0, 101), ('NaN', 0, 0),
])
def test_invalid_input(amount, coupon, loyalty):
    with pytest.raises(ValueError):
        final_price('A', amount, coupon, loyalty)
    assert not used_orders


def test_duplicate_order():
    final_price('A', 100)
    with pytest.raises(ValueError, match='already discounted'):
        final_price('A', 100)


def test_zero_amount():
    assert final_price('A', 0, 10) == Decimal('0.00')
