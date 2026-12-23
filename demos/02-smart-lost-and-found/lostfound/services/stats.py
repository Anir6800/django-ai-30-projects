"""Numbers for the dashboard."""
from django.db.models import Count

from lostfound.models import CATEGORIES, Claim, Item


def dashboard_stats(user):
    items = Item.objects.all()
    waiting = items.filter(returned=False)
    places = waiting.values("place__name").annotate(total=Count("id")).order_by("-total")[:6]
    by_category = dict(
        waiting.values_list("category").annotate(total=Count("id")).order_by("-total")
    )
    names = dict(CATEGORIES)
    return {
        "lost": waiting.filter(kind="lost").count(),
        "found": waiting.filter(kind="found").count(),
        "returned": items.filter(returned=True).count(),
        "claims": Claim.objects.filter(item__owner=user, status="pending").count(),
        "place_chart": {
            "labels": [row["place__name"] for row in places],
            "values": [row["total"] for row in places],
        },
        "category_chart": {
            "labels": [names[key] for key in by_category],
            "values": list(by_category.values()),
        },
    }
