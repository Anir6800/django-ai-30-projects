"""Numbers for the dashboard."""
from django.db.models import Count

from plantcare.models import Checkup


def dashboard_stats(user):
    checkups = Checkup.objects.filter(leaf__owner=user).select_related("leaf__crop")
    rows = checkups.values("sign").annotate(total=Count("id")).order_by("-total")
    names = dict(Checkup.RESULTS)
    recent = [checkup for checkup in checkups[:10] if checkup.shares][::-1]  # oldest first
    return {
        "photos": user.leaves.count(),
        "checkups": checkups.count(),
        "with_sign": checkups.filter(sign__in=["brown", "yellow", "white"]).count(),
        "sign_chart": {
            "labels": [names[row["sign"]] for row in rows],
            "values": [row["total"] for row in rows],
        },
        "green_chart": {
            "labels": [f"{c.created_at:%d %b}: {c.leaf}" for c in recent],
            "values": [c.shares["green"] for c in recent],
        },
    }
