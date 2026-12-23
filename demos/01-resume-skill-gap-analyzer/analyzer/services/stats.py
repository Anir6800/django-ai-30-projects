"""Numbers for the dashboard."""
from collections import Counter

from django.db.models import Avg, Max


def dashboard_stats(user):
    analyses = user.analyses.select_related("job")
    totals = analyses.aggregate(average=Avg("score"), best=Max("score"))
    recent = list(analyses[:10])[::-1]  # the last 10 results, oldest first
    counter = Counter(skill for analysis in analyses for skill in analysis.missing)
    top = counter.most_common(6)
    return {
        "count": analyses.count(),
        "average": round(totals["average"] or 0),
        "best": totals["best"] or 0,
        "score_chart": {
            "labels": [f"{a.created_at:%d %b}: {a.job.title}" for a in recent],
            "values": [a.score for a in recent],
        },
        "skill_chart": {
            "labels": [name for name, _ in top],
            "values": [total for _, total in top],
        },
    }
