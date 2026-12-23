"""Measures the colours of a leaf and looks for signs of disease. No AI needed."""

# How much of the leaf (in %) must have this colour before we call it a sign.
LIMITS = {"brown": 8, "yellow": 20, "white": 12}


def pixel_colour(hue, strength, light):
    """Names one pixel. Pillow gives all three numbers from 0 to 255."""
    if strength < 45:
        return "white" if light > 175 else "other"  # grey, black or shadow
    if hue < 27 or hue > 240:
        return "brown" if light < 190 else "other"
    if hue < 45:
        return "yellow" if light > 110 else "brown"
    return "green" if hue < 125 else "other"


def colour_shares(photo):
    """Share of each leaf colour in %, or None when no leaf is visible."""
    w, h = photo.size
    middle = photo.crop((w // 5, h // 5, w * 4 // 5, h * 4 // 5))  # skip the background
    data = middle.resize((100, 100)).convert("HSV").tobytes()
    counts = {"green": 0, "yellow": 0, "brown": 0, "white": 0, "other": 0}
    for i in range(0, len(data), 3):
        counts[pixel_colour(*data[i:i + 3])] += 1
    total = 10_000 - counts.pop("other")
    if total < 4_000 or counts["white"] > 0.9 * total:
        return None
    return {name: round(100 * count / total) for name, count in counts.items()}


def check_leaf(photo):
    shares = colour_shares(photo)
    if shares is None:
        return {"sign": "unclear", "confidence": "none", "shares": {}}
    # 1.0 means exactly at the limit. The strongest sign wins.
    strength = {sign: shares[sign] / limit for sign, limit in LIMITS.items()}
    sign = max(strength, key=strength.get)
    if strength[sign] < 1:
        return {"sign": "none", "confidence": "low", "shares": shares}
    # We never say "high", because many problems can have the same colour.
    confidence = "medium" if strength[sign] >= 2 else "low"
    return {"sign": sign, "confidence": confidence, "shares": shares}
