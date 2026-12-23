"""Makes a short summary by counting words. No AI needed. It works for English text."""
import re
from collections import Counter

from .signs import find_signs

COMMON_WORDS = set("""
a about after again also an and another any are as at be because been before both but by can could did
do does each for from get gets had has have he her his how if in into is it its last many may more most
new next no not now of on one only or other our out over said same say says she should so some such than
that the their them then there these they this three to two until up very was we were what when where
which while who will with would you your
""".split())


def split_sentences(text):
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [part.strip() for part in parts if part.strip()]


def key_words(text):
    words = re.findall(r"[a-z]+", text.lower())
    return [word for word in words if len(word) > 2 and word not in COMMON_WORDS]


def sentence_score(sentence, counts):
    words = key_words(sentence)
    if len(words) < 3:
        return 0  # very short sentences say little
    score = sum(counts[word] for word in words) / len(words)
    # Every sign makes the score smaller, so calm sentences often win.
    return score / (1 + 3 * len(find_signs(sentence)))


def make_summary(text, how_many=3):
    sentences = split_sentences(text)
    counts = Counter(key_words(text))
    best = sorted(sentences, key=lambda s: sentence_score(s, counts), reverse=True)[:how_many]
    return [sentence for sentence in sentences if sentence in best]  # original order
