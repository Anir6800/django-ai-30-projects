"""Gives every film a score for the user's wishes. No AI needed."""

# The biggest number of points for each wish.
MOOD_POINTS, GENRE_POINTS, LANGUAGE_POINTS, TIME_POINTS = 40, 25, 20, 15


def score_movie(movie, moods=(), genre="", language="", max_minutes=None):
    """Returns (score from 0 to 100, list of reasons)."""
    points, possible, reasons = 0, 0, []
    if moods:
        possible += MOOD_POINTS
        shared = [mood for mood in moods if mood in movie.mood_list()]
        points += MOOD_POINTS * len(shared) / len(moods)
        if shared:
            reasons.append(f"Fits your mood: {', '.join(shared)}")
    if genre:
        possible += GENRE_POINTS
        if movie.genre == genre:
            points += GENRE_POINTS
            reasons.append(f"{movie.get_genre_display()}, as you asked")
    if language:
        possible += LANGUAGE_POINTS
        if movie.language == language:
            points += LANGUAGE_POINTS
            reasons.append(f"In {movie.get_language_display()}")
    if max_minutes:
        possible += TIME_POINTS
        if movie.minutes is None:  # TMDB has already checked the length
            points += TIME_POINTS
            reasons.append(f"Not longer than {max_minutes} minutes")
        elif movie.minutes <= max_minutes:
            points += TIME_POINTS
            reasons.append(f"{movie.minutes} minutes, inside your limit of {max_minutes}")
    return (round(100 * points / possible) if possible else 0), reasons


def pick_movies(movies, wishes, watched_ids=(), limit=6):
    """The best films first. Films that the user has watched are left out."""
    results = []
    for movie in movies:
        if movie.pk in watched_ids:
            continue
        score, reasons = score_movie(movie, **wishes)
        if score:
            results.append({
                "id": movie.pk, "title": movie.title, "year": movie.year,
                "genre": movie.get_genre_display(), "language": movie.get_language_display(),
                "minutes": movie.minutes, "score": score, "reasons": reasons,
                "link": getattr(movie, "link", ""),
            })
    results.sort(key=lambda item: (-item["score"], item["title"]))
    return results[:limit]
