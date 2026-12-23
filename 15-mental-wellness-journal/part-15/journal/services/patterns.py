"""Finds simple patterns in the journal. It shows what happens together, not why."""
import re
from collections import defaultdict
from datetime import timedelta

from .safety import needs_help

SMALL_WORDS = set("""about after again also back been before could does done down each even ever
every from have here into just like made make more most much only other over really same some still
than that their them then there these they thing things this today very want went were what when
where which while will with would your did not and the was for had got felt feel feeling bit lot
too but out all day days class both because""".split())


def average(numbers):
    numbers = list(numbers)
    return round(sum(numbers) / len(numbers), 1) if numbers else None


def compare_weeks(entries, today):
    """Average mood of the last 7 days and of the 7 days before."""
    week, before = today - timedelta(days=7), today - timedelta(days=14)
    return {
        "this_week": average(e.mood for e in entries if week < e.date <= today),
        "last_week": average(e.mood for e in entries if before < e.date <= week),
    }


def word_moods(entries):
    """For every word: the moods of the entries where it appears."""
    moods = defaultdict(list)
    for entry in entries:
        if needs_help(entry.text):
            continue  # very hard days are left out of the word lists
        words = set(re.findall(r"[a-z]{3,}", entry.text.lower())) - SMALL_WORDS
        for word in words:
            moods[word].append(entry.mood)
    return moods


def find_words(entries, limit=5):
    """Words from 2 or more entries, split into better days and harder days."""
    usual = average(e.mood for e in entries)
    found = [
        {"word": word, "times": len(moods), "average": average(moods)}
        for word, moods in word_moods(entries).items() if len(moods) >= 2
    ]
    found.sort(key=lambda f: (f["average"], f["word"]))
    better = [f for f in reversed(found) if f["average"] > usual]
    harder = [f for f in found if f["average"] < usual]
    return better[:limit], harder[:limit]
