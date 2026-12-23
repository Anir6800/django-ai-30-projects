"""Compares the words of a phrase with the words that were heard. No AI needed."""
import unicodedata
from difflib import SequenceMatcher
from itertools import zip_longest

CLOSE = 0.6  # 1.0 means the same spelling, 0.0 means nothing in common


def split_words(text):
    """Small letters, no punctuation. Works for Hindi and for accents too."""
    text = unicodedata.normalize("NFC", text).casefold().replace("\u2019", "'").replace("-", " ")
    # L = letters, M = marks (such as Hindi vowel signs), N = numbers
    words = (
        "".join(c for c in word if c == "'" or unicodedata.category(c)[0] in "LMN")
        for word in text.split()
    )
    return [word for word in words if word]


def compare_pair(word, heard):
    if not word:
        return {"word": heard, "heard": heard, "status": "extra"}
    if not heard:
        return {"word": word, "heard": "", "status": "missed"}
    if word == heard:
        return {"word": word, "heard": heard, "status": "correct"}
    likeness = SequenceMatcher(None, word, heard).ratio()
    status = "close" if likeness >= CLOSE else "missed"
    return {"word": word, "heard": heard, "status": status}


def compare(phrase, said):
    target, spoken = split_words(phrase), split_words(said)
    words = []
    for _, a, b, c, d in SequenceMatcher(None, target, spoken, autojunk=False).get_opcodes():
        for word, heard in zip_longest(target[a:b], spoken[c:d], fillvalue=""):
            words.append(compare_pair(word, heard))

    correct = sum(item["status"] == "correct" for item in words)
    close = sum(item["status"] == "close" for item in words)
    longest = max(len(target), len(spoken), 1)  # extra words make the score lower
    return {
        "score": round(100 * (correct + close / 2) / longest),
        "words": words,
        "missed": [item["word"] for item in words if item["status"] in ("close", "missed")],
    }
