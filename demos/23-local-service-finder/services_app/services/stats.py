"""Numbers for the dashboard."""
from collections import Counter

from django.db.models import Avg

from services_app.models import Booking, Category, Provider


def dashboard_stats(user):
    counts = Counter(user.bookings.values_list("status", flat=True))
    prices = dict(
        Provider.objects.order_by().values_list("category").annotate(average=Avg("rate"))
    )
    return {
        "count": sum(counts.values()),
        "completed": counts["completed"],
        "incoming": Booking.objects.filter(provider__owner=user, status="requested").count(),
        "status_chart": {
            "labels": ["Waiting", "Accepted", "Declined", "Completed", "Cancelled"],
            "values": [counts[value] for value in Booking.Status.values],
        },
        "price_chart": {
            "labels": Category.labels,
            "values": [round(prices.get(value, 0)) for value in Category.values],
        },
    }
