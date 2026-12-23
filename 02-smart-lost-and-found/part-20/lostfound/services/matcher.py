"""Compares a lost item with a found item. No AI needed."""
import re

WEIGHTS = {"Words": 25, "Category": 20, "Colour": 15, "Place": 15, "Date": 10, "Photo": 15}
COMMON_WORDS = {"the", "and", "with", "was", "has", "one", "two", "there", "inside", "near",
                "found", "lost", "left", "small", "old", "its", "from", "this", "that"}
MINIMUM_SCORE = 45


def get_words(item):
    words = re.findall(r"[a-z0-9]{3,}", f"{item.title} {item.description}".lower())
    return set(words) - COMMON_WORDS


def compare_words(lost, found):
    a, b = get_words(lost), get_words(found)
    return len(a & b) / min(len(a), len(b)) if a and b else 0


def compare_places(lost, found):
    if lost.place == found.place:
        return 1
    return 0.5 if lost.place.area == found.place.area else 0


def compare_dates(lost, found):
    days = (found.date - lost.date).days
    if days < -1:  # found before it was lost, so it is another item
        return 0
    return max(0, 1 - abs(days) / 14)


def compare_photos(lost, found):
    different = (int(lost.photo_hash, 16) ^ int(found.photo_hash, 16)).bit_count()
    # Unrelated photos still agree on about half of the 64 answers, so half counts as 0.
    return max(0, 1 - different / 32)


def compare(lost, found):
    parts = {
        "Words": compare_words(lost, found),
        "Category": int(lost.category == found.category),
        "Colour": int(lost.colour == found.colour),
        "Place": compare_places(lost, found),
        "Date": compare_dates(lost, found),
    }
    if lost.photo_hash and found.photo_hash:
        parts["Photo"] = compare_photos(lost, found)
    points = sum(WEIGHTS[name] * value for name, value in parts.items())
    possible = sum(WEIGHTS[name] for name in parts)
    reasons = [
        {"name": name, "percent": round(100 * value)} for name, value in parts.items()
    ]
    return {"score": round(100 * points / possible), "reasons": reasons}


def find_matches(item, others):
    """Items of the other kind with a good score, best first."""
    matches = []
    for other in others:
        if other.kind == item.kind:
            continue
        lost, found = (item, other) if item.kind == "lost" else (other, item)
        match = {"item": other, **compare(lost, found)}
        if match["score"] >= MINIMUM_SCORE:
            matches.append(match)
    return sorted(matches, key=lambda match: match["score"], reverse=True)
