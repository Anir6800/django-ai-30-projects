"""Finds a fair price from similar items on our own website. No AI needed."""

MIN_ITEMS = 3


def weight(product, other):
    """Items that are more similar count more: from 1 to 4."""
    points = 1
    if other.condition == product.condition:
        points += 2
    if abs(other.age_years - product.age_years) <= 1:
        points += 1
    return points


def fair_price(product, others):
    """others: products of the same category. Returns None when there are too few."""
    others = list(others)
    if len(others) < MIN_ITEMS:
        return None
    # Example: price 6,000 and price when new 12,000 gives a share of 0.5.
    total = weights = 0
    for other in others:
        points = weight(product, other)
        total += points * other.price / other.original_price
        weights += points
    share = total / weights
    middle = share * product.original_price
    low, high = round_to_ten(middle * 0.9), round_to_ten(middle * 1.1)
    if product.price < low:
        verdict = "low"
    elif product.price > high:
        verdict = "high"
    else:
        verdict = "fair"
    return {"low": low, "high": high, "share": round(100 * share),
            "count": len(others), "verdict": verdict}


def round_to_ten(value):
    return round(value / 10) * 10
