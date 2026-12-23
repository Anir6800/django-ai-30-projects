"""Real films from TMDB (themoviedb.org), or our own sample films."""
import logging

import requests
from django.conf import settings

from movies.models import Movie

logger = logging.getLogger(__name__)
API_URL = "https://api.themoviedb.org/3/discover/movie"
# TMDB uses numbers for genres.
GENRE_IDS = {
    "action": 28, "adventure": 12, "animation": 16, "comedy": 35, "drama": 18, "family": 10751,
    "horror": 27, "music": 10402, "mystery": 9648, "romance": 10749, "science": 878,
}
# TMDB does not know moods, so we choose genres that usually fit.
MOOD_GENRES = {
    "funny": ["comedy"], "exciting": ["action", "adventure"], "relaxing": ["family", "animation"],
    "emotional": ["drama"], "inspiring": ["music", "family"], "romantic": ["romance"],
    "scary": ["horror"], "thoughtful": ["mystery", "science"],
}


def get_movies(samples, wishes):
    """Returns (films, source). Source is "tmdb" or "demo"."""
    if settings.TMDB_TOKEN:
        try:
            movies = ask_tmdb(**wishes)
            if movies:
                return movies, "tmdb"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so the token never reaches the logs.
            logger.warning("TMDB failed: %s", type(error).__name__)
    return samples, "demo"


def ask_tmdb(moods=(), genre="", language="", max_minutes=None):
    genres = [genre] if genre else [g for mood in moods for g in MOOD_GENRES[mood]]
    params = {
        "include_adult": "false", "sort_by": "popularity.desc", "vote_count.gte": 50,
        "with_genres": "|".join(str(GENRE_IDS[g]) for g in genres),  # | means OR
        "with_original_language": language, "with_runtime.lte": max_minutes,
    }
    response = requests.get(
        API_URL,
        headers={"Authorization": f"Bearer {settings.TMDB_TOKEN}"},
        params={name: value for name, value in params.items() if value},
        timeout=15,
    )
    response.raise_for_status()
    films = [make_movie(film, genre) for film in response.json().get("results", [])]
    return [film for film in films if film]


def make_movie(film, wanted_genre):
    """A TMDB film becomes a Movie object. It is not saved in our database."""
    genres = [name for name, number in GENRE_IDS.items() if number in film.get("genre_ids", [])]
    if not genres or not film.get("title"):
        return None
    moods = [mood for mood, fits in MOOD_GENRES.items() if set(fits) & set(genres)]
    movie = Movie(
        title=film["title"], genre=wanted_genre if wanted_genre in genres else genres[0],
        moods=", ".join(moods), language=film.get("original_language", ""),
        year=(film.get("release_date") or "")[:4] or None,
    )
    movie.link = f"https://www.themoviedb.org/movie/{film.get('id')}"
    return movie
