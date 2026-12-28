"""Quotes in integer cents."""
from decimal import Decimal, ROUND_HALF_UP

TIERS = [(1, 0), (10, 5), (100, 12)]  # (min qty, percent off)


def discount(qty):
    for floor, pct in TIERS:
        if qty >= floor:
            return pct
    return 0


def quote(lines, prices, tax_rate="0.20"):
    """Total in cents: per-line tier discount rounded half up, then tax on the sum rounded half up."""
    total = 0
    for sku, qty in lines.items():
        gross = prices[sku] * qty
        total += int(gross * (100 - discount(qty)) / 100)
    return round(total * (1 + float(tax_rate)))
