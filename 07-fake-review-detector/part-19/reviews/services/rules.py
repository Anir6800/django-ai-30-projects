"""Looks for suspicious signs in a review. No AI needed."""
import re
from collections import Counter

from .similarity import get_words, most_similar

SALES_WORDS = ["buy now", "must buy", "limited offer", "best ever", "guaranteed", "best seller",
               "best quality", "highly recommended", "100%"]
GOOD_WORDS = {"amazing", "best", "excellent", "good", "great", "happy", "love", "nice", "perfect"}
BAD_WORDS = {"bad", "broke", "broken", "fake", "poor", "refused", "stopped", "useless", "waste", "worst"}
SMALL_WORDS = {"a", "an", "and", "are", "but", "for", "i", "in", "is", "it", "my", "of", "on",
               "so", "the", "this", "to", "too", "very", "was", "with"}


def find_signs(text, rating, other_texts):
    """Returns the suspicious signs in one review."""
    signs = [
        check_repeats(text), check_capitals(text), check_marks(text),
        check_sales(text), check_short(text, rating), check_rating(text, rating),
        check_copy(text, other_texts),
    ]
    return [sign for sign in signs if sign]


def add_points(signs):
    return min(100, sum(sign["points"] for sign in signs))


def make_sign(name, points, reason):
    return {"name": name, "points": points, "reason": reason}


def check_repeats(text):
    counts = Counter(word for word in get_words(text) if word not in SMALL_WORDS)
    word, times = counts.most_common(1)[0] if counts else ("", 0)
    if times >= 3:
        return make_sign("Repeated word", 25, f'The word "{word}" is used {times} times.')


def check_capitals(text):
    words = re.findall(r"\b[A-Z]{3,}\b", text)
    if len(words) >= 3:
        return make_sign("Many capital words", 20, f"{len(words)} words are fully in capital letters.")


def check_marks(text):
    marks = text.count("!")
    if marks >= 3:
        return make_sign("Many ! marks", 15, f"The review has {marks} exclamation marks.")


def check_sales(text):
    found = [phrase for phrase in SALES_WORDS if phrase in text.lower()]
    if found:
        points = min(35, 15 + 10 * len(found))
        return make_sign("Sales words", points, "It sounds like an advertisement: " + ", ".join(found) + ".")


def check_short(text, rating):
    count = len(get_words(text))
    if count < 8 and rating in (1, 5):
        return make_sign("Very short", 20, f"Only {count} words with an extreme rating of {rating}.")


def check_rating(text, rating):
    words = set(get_words(text))
    good, bad = len(words & GOOD_WORDS), len(words & BAD_WORDS)
    if (rating >= 4 and bad >= 2 and bad > good) or (rating <= 2 and good >= 2 and good > bad):
        return make_sign("Rating does not fit", 30, f"The words do not match a rating of {rating}.")


def check_copy(text, other_texts):
    similarity, other = most_similar(text, list(other_texts))
    if similarity >= 0.8:
        reason = f'{similarity:.0%} similar to another review: "{other[:80]}..."'
        return make_sign("Copied text", 45, reason)
