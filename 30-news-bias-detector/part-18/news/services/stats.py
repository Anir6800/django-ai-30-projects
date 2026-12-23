"""Numbers for the dashboard."""
from django.db.models import Avg

from .signs import KINDS


def dashboard_stats(user):
    reports = user.reports.select_related("article")
    recent = list(reports[:10])[::-1]  # the last 10 reports, oldest first
    totals = {kind: sum(r.counts.get(kind, 0) for r in reports) for kind in KINDS}
    return {
        "count": len(reports),
        "average": round(reports.aggregate(value=Avg("rate"))["value"] or 0, 1),
        "calm": sum(r.level == "Few signs" for r in reports),
        "line_chart": {
            "labels": [f"{r.created_at:%d %b}: {r.article.title}" for r in recent],
            "values": [r.rate for r in recent],
        },
        "bar_chart": {
            "labels": [KINDS[kind][0] for kind in totals],
            "values": list(totals.values()),
        },
    }
