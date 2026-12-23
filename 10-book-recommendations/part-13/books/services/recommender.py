"""Suggests books from your ratings and your mood today. No AI needed."""
from collections import Counter

# The biggest number of points for each part.
GENRE_POINTS, TASTE_POINTS, MOOD_POINTS = 40, 30, 30


def learn_taste(readings):
    """5 stars give +2, 4 stars +1, 3 stars 0, 2 stars -1 and 1 star -2."""
    genres, moods = Counter(), Counter()
    for reading in readings:
        if reading.rating:
            genres[reading.book.genre] += reading.rating - 3
            for mood in reading.book.mood_list():
                moods[mood] += reading.rating - 3
    return genres, moods


def share(value, counter):
    """How strong is this like compared with the strongest like? From 0 to 1."""
    best = max(counter.values(), default=0)
    return max(value, 0) / best if best > 0 else 0


def score_book(book, genres, moods, today):
    book_moods = book.mood_list()
    average = sum(moods[mood] for mood in book_moods) / max(len(book_moods), 1)
    points = GENRE_POINTS * share(genres[book.genre], genres)
    points += TASTE_POINTS * share(average, moods)
    possible = GENRE_POINTS + TASTE_POINTS if max(genres.values(), default=0) > 0 else 0
    if today:
        points += MOOD_POINTS * len(set(today) & set(book_moods)) / len(today)
        possible += MOOD_POINTS
    return round(100 * points / possible) if possible else 0


def find_reasons(book, liked, today):
    reasons = []
    same_genre = [r.book.title for r in liked if r.book.genre == book.genre]
    if same_genre:
        reasons.append(f"You liked {same_genre[0]}, also {book.get_genre_display().lower()}")
    book_moods = set(book.mood_list())
    for reading in liked:
        shared = [m for m in reading.book.mood_list() if m in book_moods]
        if shared and reading.book.title not in same_genre:
            reasons.append(f"{' and '.join(shared).capitalize()} like {reading.book.title}")
            break
    now = [mood for mood in today if mood in book_moods]
    if now:
        reasons.append(f"Fits your mood today: {', '.join(now)}")
    return reasons


def recommend(books, readings, today=(), limit=6):
    readings = list(readings)
    genres, moods = learn_taste(readings)
    liked = sorted((r for r in readings if (r.rating or 0) >= 4), key=lambda r: -r.rating)
    known = {reading.book_id for reading in readings}
    results = []
    for book in books:
        if book.pk in known:
            continue  # it is already on the user's list
        score = score_book(book, genres, moods, today)
        reasons = find_reasons(book, liked, today)
        if score and reasons:
            results.append({
                "id": book.pk, "title": book.title, "author": book.author,
                "genre": book.get_genre_display(), "score": score, "reasons": reasons,
            })
    results.sort(key=lambda r: (-r["score"], r["title"]))
    return results[:limit]
