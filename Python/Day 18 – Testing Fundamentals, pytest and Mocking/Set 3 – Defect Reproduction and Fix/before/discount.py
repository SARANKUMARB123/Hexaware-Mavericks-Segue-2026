from decimal import Decimal

CAP = Decimal('30')
used_orders = set()


def final_price(order_id, amount, coupon=0, loyalty=0):
    amount, coupon, loyalty = map(lambda x: Decimal(str(x)), (amount, coupon, loyalty))
    if not all(x.is_finite() for x in (amount, coupon, loyalty)):
        raise ValueError('Values must be finite')
    if amount < 0 or not 0 <= coupon <= 100 or not 0 <= loyalty <= 100:
        raise ValueError('Invalid amount or discount')
    if order_id in used_orders:
        raise ValueError('Order already discounted')
    discount = min(coupon + loyalty, CAP)
    if coupon and loyalty:
        discount += min(coupon + loyalty, CAP)  # defect: applies combined discount twice
    result = (amount * (1 - discount / 100)).quantize(Decimal('0.01'))
    used_orders.add(order_id)
    return result
