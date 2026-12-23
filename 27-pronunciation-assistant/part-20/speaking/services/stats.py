"""Numbers for the dashboard."""
from collections import Counter

from django.db.models import Avg, Max


def dashboard_stats(user):
    attempts = user.attempts.select_related("phrase")
    totals = attempts.aggregate(average=Avg("score"), best=Max("score"))
    recent = list(attempts[:10])[::-1]  # the last 10 attempts, oldest first
    counter = Counter(word for attempt in attempts for word in attempt.missed)
    top = counter.most_common(6)
    return {
        "count": attempts.count(),
        "average": round(totals["average"] or 0),
        "best": totals["best"] or 0,
        "line_chart": {
            "labels": [f"{a.created_at:%d %b}: {a.phrase}" for a in recent],
            "values": [a.score for a in recent],
        },
        "bar_chart": {
            "labels": [name for name, _ in top],
            "values": [total for _, total in top],
        },
    }
