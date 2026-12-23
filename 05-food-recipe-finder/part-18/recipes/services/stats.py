"""Numbers for the dashboard."""
from collections import Counter

from django.db.models import Avg


def dashboard_stats(user):
    searches = user.searches.all()
    average = searches.aggregate(value=Avg("best_score"))["value"] or 0
    recent = list(searches[:10])[::-1]  # the last 10 searches, oldest first
    # Look only at the best 3 recipes of each search. Those are worth shopping for.
    counter = Counter(
        name for search in searches
        for recipe in search.results[:3] for name in recipe["missing"]
    )
    top = counter.most_common(6)
    return {
        "count": searches.count(),
        "average": round(average),
        "ready": searches.filter(best_score=100).count(),
        "score_chart": {
            "labels": [f"{s.created_at:%d %b}: {s.ingredients[:30]}" for s in recent],
            "values": [s.best_score for s in recent],
        },
        "missing_chart": {
            "labels": [name for name, _ in top],
            "values": [total for _, total in top],
        },
    }
