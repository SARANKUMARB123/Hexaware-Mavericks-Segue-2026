
from dataclasses import dataclass
from functools import reduce, partial
from datetime import date


@dataclass
class Order:
    order_id: int
    amount: float
    pincode: str
    stock: int
    coupon_expiry: date
    payment_mode: str


# TASK 1: Five validation rules

def valid_amount(order):
    return order.amount > 0


def valid_pincode(order):
    return (
        len(order.pincode) == 6
        and order.pincode.isascii()
        and order.pincode.isdigit()
        and order.pincode[0] != "0"
    )


def stock_available(order):
    return order.stock > 0


def coupon_valid(order):
    return order.coupon_expiry >= date.today()


def payment_allowed(order):
    return order.payment_mode in {"UPI", "Card", "COD"}


# TASK 2: Combining validation rules

def and_(*rules):
    return lambda order: all(rule(order) for rule in rules)


def or_(*rules):
    return lambda order: any(rule(order) for rule in rules)


def negate(rule):
    return lambda order: not rule(order)


validate_order = and_(
    valid_amount,
    valid_pincode,
    stock_available,
    coupon_valid,
    payment_allowed
)


# Sample list of 10 orders

future = date(2099, 12, 31)
expired = date(2020, 1, 1)

orders = [
    Order(101, 1000, "600001", 5, future, "UPI"),
    Order(102, 2000, "600002", 3, future, "Card"),
    Order(103, -500, "600003", 2, future, "COD"),
    Order(104, 1500, "123", 4, future, "UPI"),
    Order(105, 3000, "600005", 0, future, "Card"),
    Order(106, 2500, "600006", 5, expired, "UPI"),
    Order(107, 4000, "600007", 2, future, "Cheque"),
    Order(108, 5000, "600008", 6, future, "COD"),
    Order(109, 3500, "600009", 4, future, "UPI"),
    Order(110, 4500, "600010", 3, future, "Card")
]


valid_orders = list(filter(validate_order, orders))

invalid_orders = list(
    filter(negate(validate_order), orders)
)

stock_or_coupon = list(
    filter(or_(stock_available, coupon_valid), orders)
)

print("VALID ORDERS")
for order in valid_orders:
    print(order.order_id, order.amount)

print("\nINVALID ORDERS")
for order in invalid_orders:
    print(order.order_id)

print("\nStock available OR coupon valid:")
print([order.order_id for order in stock_or_coupon])


# TASK 3: map() and reduce()

amounts = list(map(lambda order: order.amount, valid_orders))

total_payable = reduce(
    lambda a, b: a + b, amounts, 0
)

highest_value = reduce(
    lambda a, b: max(a, b), amounts, 0
)

print("\nTotal Payable: Rs.", total_payable)
print("Highest Order Value: Rs.", highest_value)


# TASK 4: Tax calculators using partial()

def calculate_tax(amount, rate):
    if amount <= 0:
        raise ValueError("Amount must be positive")

    return amount + (amount * rate / 100)


tamil_nadu_tax = partial(calculate_tax, rate=5)
kerala_tax = partial(calculate_tax, rate=12)
karnataka_tax = partial(calculate_tax, rate=18)

print("\nSTATE-WISE AMOUNT INCLUDING TAX")
print("Tamil Nadu:", tamil_nadu_tax(1000))
print("Kerala:", kerala_tax(1000))
print("Karnataka:", karnataka_tax(1000))


# TASK 5: None handling and walrus operator

def find_order_by_id(orders, order_id) -> Order | None:
    for order in orders:
        if order.order_id == order_id:
            return order

    return None


print("\nORDER SEARCH")

if (order := find_order_by_id(orders, 101)) is not None:
    print("Order Found:", order.order_id, order.amount)
else:
    print("Order Not Found")


if (order := find_order_by_id(orders, 999)) is not None:
    print("Order Found:", order.order_id)
else:
    print("Order Not Found")


# Guard clause

def process_order(order):
    if order is None:
        raise ValueError("Order does not exist")

    if not validate_order(order):
        raise ValueError("Order validation failed")

    return f"Order {order.order_id} processed successfully"


print("\nORDER PROCESSING")
print(process_order(find_order_by_id(orders, 101)))


# TEST CASES

assert valid_amount(orders[0]) is True
assert valid_amount(orders[2]) is False
assert valid_pincode(orders[3]) is False
assert stock_available(orders[4]) is False
assert coupon_valid(orders[5]) is False
assert payment_allowed(orders[6]) is False

assert len(valid_orders) == 5
assert len(invalid_orders) == 5
assert total_payable == 16000
assert highest_value == 5000

assert tamil_nadu_tax(1000) == 1050
assert kerala_tax(1000) == 1120
assert karnataka_tax(1000) == 1180

assert find_order_by_id(orders, 101) == orders[0]
assert find_order_by_id(orders, 999) is None

try:
    process_order(None)
except ValueError as error:
    assert str(error) == "Order does not exist"
else:
    raise AssertionError("Guard clause failed")

print("\nAll test cases passed successfully!")
