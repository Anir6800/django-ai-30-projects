from common import RUN, env
from text import K


def code(o):
    o = K.ops(o)
    V = "movies/views.py"
    env(o, '''
# Copy this file to .env. Never upload .env to GitHub.
# Optional token from themoviedb.org. Leave it empty to use the sample films.
TMDB_TOKEN=
''', '''
# Real films come from TMDB. Without a token the app uses the sample films.
TMDB_TOKEN = os.getenv('TMDB_TOKEN', '')
''')
    o.write("movies/services/tmdb.py", '''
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
''')
    P = "movies/services/picker.py"
    o.replace(P, '''        if movie.minutes <= max_minutes:
            points += TIME_POINTS
            reasons.append(f"{movie.minutes} minutes, inside your limit of {max_minutes}")
''', '''        if movie.minutes is None:  # TMDB has already checked the length
            points += TIME_POINTS
            reasons.append(f"Not longer than {max_minutes} minutes")
        elif movie.minutes <= max_minutes:
            points += TIME_POINTS
            reasons.append(f"{movie.minutes} minutes, inside your limit of {max_minutes}")
''')
    o.replace(P, '''"score": score, "reasons": reasons,
''', '''"score": score, "reasons": reasons,
                "link": getattr(movie, "link", ""),
''')
    o.replace(V, "from .services.picker import pick_movies\n", "from .services.picker import pick_movies\nfrom .services.tmdb import get_movies\n")
    o.replace(V, '''        movies = Movie.objects.visible_to(request.user)
        watched =''', '''        samples = Movie.objects.visible_to(request.user)
        movies, source = get_movies(samples, form.cleaned_data)
        watched =''')
    o.replace(V, '''"result"] = {"items": items}''', '''"result"] = {"items": items, "source": source}''')
    R = "@T@_result.html"
    o.replace(R, '''href="{% url 'movie_detail' item.id %}">''', '''href="{% if item.link %}{{ item.link }}{% else %}{% url 'movie_detail' item.id %}{% endif %}">''')
    o.replace(R, "| {{ item.minutes }} min\n", "{% if item.minutes %}| {{ item.minutes }} min{% endif %}\n        {% if item.link %}| {{ item.year|default:'' }}{% endif %}\n")
    f = o.root / "movies/templates/movies/_result.html"
    o.write(R, '''
{% if result.source == "tmdb" %}
<p><span class="badge text-bg-light border">Real films from TMDB</span>
  <small class="text-secondary d-block mt-1">
    This product uses the TMDB API but is not endorsed or certified by TMDB.</small></p>
{% else %}
<p><span class="badge text-bg-light border">Demo mode</span>
  <small class="text-secondary">These films are invented or added by you.</small></p>
{% endif %}
''' + f.read_text())


LESSON = K.lesson(
    title="Connect real films from TMDB",
    goal="Get real films from the free TMDB API, and use our sample films when there is no token.",
    outcomes=["Keep a token secret in .env", "Call an outside API from Python", "Handle errors with a fallback"],
    analogy="Our cinema has 24 films in its own box. TMDB is a huge film store in another city. If the phone line to the store is dead, we still show a film from our own box.",
    concepts=[("API token", "A password for a service. Never put it in code or on GitHub."),
              ("Parameters", "The wishes we send with the request, such as language and length."),
              ("Fallback", "A second plan that keeps the app working when the first one fails.")],
    code=[("movies/services/tmdb.py", "def get_movies", 11, "Try TMDB, then samples", ["No token means sample films.", "A network problem or an empty answer also gives sample films."]),
          ("movies/services/tmdb.py", "    response = requests.get(", 9, "The API call", ["The token goes in a header, not in the address.", "Empty wishes are not sent.", "`timeout` stops us from waiting forever."]),
          ("movies/services/tmdb.py", "    movie = Movie(", 7, "Change their data to our data", ["TMDB films become normal `Movie` objects.", "So the same scoring works for both.", "We do not save them in our database."])],
    run=RUN, open="http://127.0.0.1:8000/pick/",
    build=["Install `requests` and `python-dotenv`.", "Copy `.env.example` to `.env` and load it in settings.", "Optional: make a free account on themoviedb.org, open Settings, then API, and copy the API Read Access Token to `TMDB_TOKEN=`.", "Write `services/tmdb.py`.", "Show the source in `_result.html`.", "Keep the TMDB notice on the page. TMDB asks for the notice and its logo when you use its data."],
    expected=["Without a token: sample films with a Demo mode badge", "With a token: real films with a Real films from TMDB badge", "The page works even when the internet is off"],
    mistakes=[("Demo mode is still showing with a token", "The file must be named `.env`, not `.env.txt`. Restart the server and read the terminal."),
              ("`401 Unauthorized`", "Copy the long API Read Access Token, not the short API key."),
              ("The token was uploaded to GitHub", "Make a new token on the TMDB website immediately.")],
    task=["Create a .env file and read it in settings.", "Ask TMDB for films with the user's wishes.", "Use the sample films when TMDB does not answer.", "Show on the page where the films come from."],
    done=["The page works without a token", ".env is listed in .gitignore", "Turning off the internet does not crash the page"],
    extra="Show the first line of the TMDB `overview` text under each real film.",
    quiz=[("Why is the token in .env?", "To keep it out of the code and GitHub."),
          ("Does TMDB know our moods?", "No. We choose genres that usually fit the mood."),
          ("What happens when TMDB does not answer?", "The app shows sample films and says so.")])
