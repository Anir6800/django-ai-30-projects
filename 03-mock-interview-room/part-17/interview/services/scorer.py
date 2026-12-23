"""Marks an answer with simple rules. No AI needed."""
import re

FILLERS = ["um", "uh", "hmm", "basically", "actually", "you know", "i mean", "sort of"]


def count_phrase(phrase, text):
    # The letter before and after must not be part of a longer word. A final "s" is fine.
    pattern = r"(?<!\w)" + re.escape(phrase.strip().lower()) + r"s?(?!\w)"
    return len(re.findall(pattern, text.lower()))


def has_point(point, text):
    """A point such as "table/tables" is found if one of its names is in the text."""
    return any(count_phrase(name, text) for name in point.split("/") if name.strip())


def score_answer(text, key_points):
    points = [point.strip() for point in key_points.split(",") if point.strip()]
    found = [point for point in points if has_point(point, text)]
    missed = [point for point in points if point not in found]
    words = len(text.split())
    fillers = sum(count_phrase(filler, text) for filler in FILLERS)

    point_marks = 70 * len(found) / len(points) if points else 0
    length_marks = 20 * min(words, 30) / 30
    clear_marks = max(0, 10 - 2 * fillers) if words >= 10 else 0
    return {
        "score": round(point_marks + length_marks + clear_marks),
        "found": [point.split("/")[0] for point in found],
        "missed": [point.split("/")[0] for point in missed],
        "words": words,
        "fillers": fillers,
    }


def review(answers):
    """Marks every answer and calculates the average."""
    results = [
        {"question_text": a.question_text, "text": a.text, "by_voice": a.by_voice,
         **score_answer(a.text, a.key_points)}
        for a in answers
    ]
    average = sum(result["score"] for result in results) / len(results) if results else 0
    return {"score": round(average), "answers": results}
