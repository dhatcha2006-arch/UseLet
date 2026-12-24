from decimal import Decimal, ROUND_HALF_UP


def to_decimal(value):
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def format_inr(amount):
    d = to_decimal(amount)
    return f"₹{d:,.2f}"
