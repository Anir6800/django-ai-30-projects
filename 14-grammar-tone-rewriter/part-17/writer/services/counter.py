"""Counts words and sentences and guesses the reading time."""
import re

WORDS_PER_MINUTE = 200


def count_text(text):
    words = re.findall(r"[\w'-]+", text)
    sentences = [part for part in re.split(r"[.!?]+", text) if part.strip()]
    average = round(len(words) / len(sentences)) if sentences else 0
    return {
        "words": len(words),
        "sentences": len(sentences),
        "average": average,
        "seconds": round(len(words) / WORDS_PER_MINUTE * 60),
        "long_sentences": average > 20,
    }
