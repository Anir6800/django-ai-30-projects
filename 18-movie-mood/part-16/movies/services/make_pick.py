"""Does the full job: find films, score them and save the result."""
from movies.models import Movie, Pick

from .picker import pick_movies
from .tmdb import get_movies


def make_pick(user, **wishes):
    movies, source = get_movies(Movie.objects.visible_to(user), wishes)
    watched = user.watchlist.filter(status="watched")
    watched_ids = set(watched.values_list("movie_id", flat=True))
    items = pick_movies(movies, wishes, watched_ids)
    return Pick.objects.create(owner=user, items=items, source=source, **wishes)
