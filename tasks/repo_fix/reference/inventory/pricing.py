"""Quotes in integer cents."""

from decimal import Decimal, ROUND_HALF_UP

TIERS = [(1, 0), (10, 5), (100, 12)]  # (min qty, percent off)


def discount(qty):
    for floor, pct in reversed(TIERS):
        if qty >= floor:
            return pct
    return 0


def round_half_up(amount):
    return int(amount.quantize(Decimal(1), ROUND_HALF_UP))


def quote(lines, prices, tax_rate="0.20"):
    """Total in cents: per-line tier discount rounded half up, then tax on the sum rounded half up."""
    total = 0
    for sku, qty in lines.items():
        gross = prices[sku] * qty
        total += round_half_up(Decimal(gross * (100 - discount(qty))) / 100)
    return round_half_up(total * (1 + Decimal(tax_rate)))
