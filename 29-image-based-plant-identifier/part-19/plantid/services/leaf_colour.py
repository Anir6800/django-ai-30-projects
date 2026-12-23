"""Reads the colour of the leaf from the photo with Pillow. No AI needed."""


def read_colour(photo):
    """Returns dark, light or other. An empty text means: no clear leaf found."""
    data = photo.resize((100, 100)).convert("HSV").tobytes()
    pixels = [data[i:i + 3] for i in range(0, len(data), 3)]
    # The background is grey, so its colour is weak. Strong colours are the leaf.
    leaf = [(hue, light) for hue, strength, light in pixels if strength > 70 and light > 40]
    if len(leaf) < 1000:  # less than 10% of the photo
        return ""
    green = [light for hue, light in leaf if 45 <= hue <= 125]
    if len(green) < len(leaf) / 2:
        return "other"
    return "dark" if sum(green) / len(green) < 135 else "light"
