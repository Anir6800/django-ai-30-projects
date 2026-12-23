"""Numbers for the dashboard."""
from collections import Counter

from django.db.models import Avg, Sum

from movies.models import MOODS


def dashboard_stats(user):
    watched = user.watchlist.filter(status="watched").select_related("movie")
    totals = watched.aggregate(rating=Avg("rating"), minutes=Sum("movie__minutes"))
    genres = Counter(item.movie.get_genre_display() for item in watched).most_common()
    moods = Counter(mood for pick in user.picks.all() for mood in pick.moods)
    return {
        "watched": watched.count(),
        "hours": round((totals["minutes"] or 0) / 60, 1),
        "average": round(totals["rating"] or 0, 1),
        "waiting": user.watchlist.filter(status="want").count(),
        "genre_chart": {
            "labels": [name for name, _ in genres],
            "values": [total for _, total in genres],
        },
        "mood_chart": {
            "labels": [name for value, name in MOODS if moods[value]],
            "values": [moods[value] for value, name in MOODS if moods[value]],
        },
    }
