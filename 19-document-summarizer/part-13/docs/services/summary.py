"""Makes a summary by counting words. No AI needed. It works for English text."""
import re
from collections import Counter

# How many sentences each length has.
LENGTHS = {"short": 3, "medium": 5, "long": 8}

COMMON_WORDS = set("""
a about above after again all also an and another any are as at away back be because been before being
below between both but by can cannot could did different do does down during each even every example
extra few first for from get gets give gives given go goes good had has have help her here his how if in
inside into is it its just keep kept last less like made make makes many may means more most much must
need needs new next no not now of often on one only or other our out over own per please real same say
says second see she should so some still such take takes than that the their them then there these they
third this three through time to too two under until up us use used uses using usually very want was
way we well were what when where which while who will with without year years you your
""".split())


def split_sentences(text):
    parts = re.split(r"(?<=[.!?])\s+|\n+", text)
    sentences = [part.strip() for part in parts if part.strip().endswith((".", "!", "?"))]
    # Headings have no full stop, so they are left out.
    return sentences or [" ".join(text.split()[:40])]


def key_words(text):
    words = re.findall(r"[a-z]+", text.lower())
    return [word for word in words if len(word) > 3 and word not in COMMON_WORDS]


def sentence_score(sentence, counts):
    words = key_words(sentence)
    # Very short sentences say little, so they get no points.
    return sum(counts[word] for word in words) / len(words) if len(words) > 3 else 0


def best_sentences(sentences, counts, how_many):
    def score(sentence):
        return sentence_score(sentence, counts)

    best = sorted(sentences, key=score, reverse=True)[:how_many]
    return [sentence for sentence in sentences if sentence in best]  # original order


def find_keywords(counts, how_many=8):
    """The most frequent words. "panel" and "panels" are counted once."""
    result = []
    for word, _ in counts.most_common(40):
        if word.rstrip("s") not in [other.rstrip("s") for other in result]:
            result.append(word)
    return result[:how_many]


def make_questions(sentences, counts, keywords, how_many=4):
    """One question for each keyword. The answer is a sentence of the document."""
    questions, used = [], set()
    ranked = sorted(sentences, key=lambda s: sentence_score(s, counts), reverse=True)
    for word in keywords:
        answer = next((s for s in ranked if word in key_words(s) and s not in used), None)
        if answer and len(questions) < how_many:
            used.add(answer)
            questions.append({
                "question": f"What does the document say about {word}?", "answer": answer,
            })
    return questions


def make_summary(text, length="medium"):
    sentences = split_sentences(text)
    counts = Counter(key_words(text))
    keywords = find_keywords(counts)
    return {
        "points": best_sentences(sentences, counts, LENGTHS[length]),
        "keywords": keywords,
        "questions": make_questions(sentences, counts, keywords),
    }


def count_words(points):
    return len(" ".join(points).split())


def percent_shorter(before, after):
    return max(0, round(100 * (1 - after / before))) if before else 0
