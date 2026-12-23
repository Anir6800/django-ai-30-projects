"""Numbers for the dashboard."""
from collections import Counter

from django.db.models import Avg, Sum

from travel.models import Plan


def dashboard_stats(user):
    plans = Plan.objects.filter(trip__owner=user).select_related("trip")
    totals = plans.aggregate(average=Avg("total_cost"), km=Sum("total_km"))
    recent = list(plans[:10])[::-1]  # the last 10 plans, oldest first
    kinds = Counter(stop["interest"] for plan in plans for stop in plan.stops).most_common()
    return {
        "count": plans.count(),
        "average": round(totals["average"] or 0),
        "km": round(totals["km"] or 0, 1),
        "cost_chart": {
            "labels": [f"{plan.trip.city} {plan.trip.date:%d %b}" for plan in recent],
            "values": [plan.total_cost for plan in recent],
        },
        "interest_chart": {
            "labels": [name for name, _ in kinds],
            "values": [total for _, total in kinds],
        },
    }
