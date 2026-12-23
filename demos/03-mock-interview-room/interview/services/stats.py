"""Numbers for the dashboard."""
from collections import Counter

from django.db.models import Avg, Max

from interview.models import Answer


def dashboard_stats(user):
    interviews = user.interviews.filter(finished_at__isnull=False).select_related("role")
    totals = interviews.aggregate(average=Avg("score"), best=Max("score"))
    recent = list(interviews[:10])[::-1]  # the last 10 interviews, oldest first
    answers = Answer.objects.filter(interview__in=interviews)
    counter = Counter(point for answer in answers for point in answer.missed)
    top = counter.most_common(6)
    return {
        "count": interviews.count(),
        "average": round(totals["average"] or 0),
        "best": totals["best"] or 0,
        "line_chart": {
            "labels": [f"{i.created_at:%d %b}: {i.role}" for i in recent],
            "values": [i.score for i in recent],
        },
        "bar_chart": {
            "labels": [name for name, _ in top],
            "values": [total for _, total in top],
        },
    }
