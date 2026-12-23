"""Numbers for the dashboard."""
from collections import Counter

from django.db.models import Avg


def dashboard_stats(user):
    reports = user.reports.select_related("snippet")
    average = reports.aggregate(average=Avg("score"))["average"]
    recent = list(reports[:10])[::-1]  # the last 10 results, oldest first
    counter = Counter(item["name"] for report in reports for item in report.problems)
    top = counter.most_common(7)
    return {
        "count": reports.count(),
        "average": round(average or 0),
        "clean": reports.filter(score=100).count(),
        "score_chart": {
            "labels": [f"{r.created_at:%d %b}: {r.snippet.title}" for r in recent],
            "values": [r.score for r in recent],
        },
        "mistake_chart": {
            "labels": [name for name, _ in top],
            "values": [total for _, total in top],
        },
    }
