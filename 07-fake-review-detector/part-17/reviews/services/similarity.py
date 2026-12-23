"""Finds copied reviews with TF-IDF and cosine similarity, in plain Python."""
import math
import re
from collections import Counter


def get_words(text):
    return re.findall(r"[a-z0-9']+", text.lower())


def make_vectors(texts):
    """One dictionary per text: {word: weight}. Rare words get a bigger weight."""
    counts = [Counter(get_words(text)) for text in texts]
    seen_in = Counter(word for count in counts for word in count)
    total = len(texts)
    return [
        {word: n * (math.log((1 + total) / (1 + seen_in[word])) + 1) for word, n in count.items()}
        for count in counts
    ]


def cosine(a, b):
    """1 means the same words. 0 means no common word."""
    dot = sum(weight * b.get(word, 0) for word, weight in a.items())
    size = math.sqrt(sum(x * x for x in a.values()) * sum(x * x for x in b.values()))
    return dot / size if size else 0


def most_similar(text, others):
    """Returns (similarity, other text) for the closest other review."""
    if not others:
        return 0, ""
    first, *rest = make_vectors([text, *others])
    scores = [cosine(first, vector) for vector in rest]
    best = max(scores)
    return best, others[scores.index(best)]
