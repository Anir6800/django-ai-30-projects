"""Numbers for the dashboard."""
from collections import Counter

from django.db.models import Avg


def dashboard_stats(user):
    checks = user.checks.select_related("review")
    average = checks.aggregate(average=Avg("score"))["average"]
    recent = list(checks[:10])[::-1]  # the last 10 results, oldest first
    counter = Counter(sign["name"] for check in checks for sign in check.signs)
    top = counter.most_common(7)
    return {
        "count": checks.count(),
        "average": round(average or 0),
        "high": checks.filter(score__gte=60).count(),
        "score_chart": {
            "labels": [f"{c.created_at:%d %b}: {c.review.product}" for c in recent],
            "values": [c.score for c in recent],
        },
        "sign_chart": {
            "labels": [name for name, _ in top],
            "values": [total for _, total in top],
        },
    }
