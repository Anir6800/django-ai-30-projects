"""Numbers for the dashboard."""
from collections import Counter

from django.db.models import Avg


def dashboard_stats(user):
    finished = user.readings.filter(status="finished").select_related("book")
    average = finished.aggregate(value=Avg("rating"))["value"] or 0
    genres = Counter(reading.book.get_genre_display() for reading in finished).most_common()
    ratings = Counter(reading.rating for reading in finished if reading.rating)
    return {
        "finished": finished.count(),
        "average": round(average, 1),
        "waiting": user.readings.filter(status="want").count(),
        "genre_chart": {
            "labels": [name for name, _ in genres],
            "values": [total for _, total in genres],
        },
        "rating_chart": {
            "labels": [f"{stars} stars" for stars in range(1, 6)],
            "values": [ratings[stars] for stars in range(1, 6)],
        },
    }
