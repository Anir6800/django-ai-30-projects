"""Reads simple facts from a photo: colours, light and shape. No AI needed."""
import math
from collections import Counter

COLOURS = {
    "black": (25, 25, 30), "white": (245, 245, 245), "grey": (135, 135, 135),
    "red": (200, 45, 40), "orange": (245, 145, 50), "golden": (240, 200, 90),
    "green": (60, 130, 60), "blue": (45, 110, 190), "sky blue": (150, 205, 240),
    "purple": (110, 45, 95), "pink": (240, 150, 180), "brown": (110, 70, 45),
    "sand": (228, 205, 158),
}


def nearest_colour(pixel):
    return min(COLOURS, key=lambda name: math.dist(COLOURS[name], pixel))


def main_colours(photo):
    """Up to three colour names that cover at least 10% of the photo."""
    data = photo.resize((40, 40)).tobytes()
    votes = Counter(nearest_colour(data[i:i + 3]) for i in range(0, len(data), 3))
    return [name for name, count in votes.most_common(3) if count >= 160]


def light(photo):
    data = photo.convert("L").resize((40, 40)).tobytes()
    average = sum(data) / len(data)  # 0 is black, 255 is white
    if average < 90:
        return "dark"
    return "bright" if average > 165 else "soft"


def shape(photo):
    ratio = photo.width / photo.height
    if ratio > 1.15:
        return "wide"
    return "tall" if ratio < 0.87 else "square"


def read_photo(photo):
    return {"colours": main_colours(photo), "light": light(photo), "shape": shape(photo)}
