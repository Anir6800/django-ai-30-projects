"""Numbers for the dashboard."""
from django.db.models import Count, Max

from plantid.models import Identification


def dashboard_stats(user):
    results = Identification.objects.filter(leaf__owner=user)
    found = results.exclude(chosen_plant=None)
    rows = found.values("chosen_plant__name").annotate(total=Count("id")).order_by("-total")
    recent = results.annotate(best=Max("matches__score")).order_by("-id").select_related("leaf")
    recent = [result for result in recent[:10] if result.best][::-1]  # oldest first
    return {
        "photos": user.leaves.count(),
        "results": results.count(),
        "plants": len(rows),
        "plant_chart": {
            "labels": [row["chosen_plant__name"] for row in rows[:8]],
            "values": [row["total"] for row in rows[:8]],
        },
        "score_chart": {
            "labels": [str(result.leaf) for result in recent],
            "values": [result.best for result in recent],
        },
    }
