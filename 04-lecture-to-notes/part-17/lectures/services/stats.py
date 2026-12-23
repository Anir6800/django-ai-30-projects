"""Numbers for the dashboard."""
from collections import Counter

from django.db.models import Avg, Max

from lectures.models import QuizResult


def dashboard_stats(user):
    notes = user.notes.select_related("lecture__subject")
    results = QuizResult.objects.filter(notes__owner=user).select_related("notes__lecture")
    totals = results.aggregate(average=Avg("score"), best=Max("score"))
    recent = list(results[:10])[::-1]  # the last 10 quizzes, oldest first
    top = Counter(item.lecture.subject.name for item in notes).most_common(6)
    return {
        "count": len(notes),
        "average": round(totals["average"] or 0),
        "best": totals["best"] or 0,
        "line_chart": {
            "labels": [f"{r.created_at:%d %b}: {r.notes.lecture.title}" for r in recent],
            "values": [r.score for r in recent],
        },
        "bar_chart": {
            "labels": [name for name, _ in top],
            "values": [total for _, total in top],
        },
    }
