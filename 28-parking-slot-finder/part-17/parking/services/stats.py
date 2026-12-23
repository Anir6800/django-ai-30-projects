"""Numbers for the dashboard."""
from django.db.models import Avg

from parking.models import HourRecord


def average_by(field):
    """The average percent for each hour or each area."""
    groups = HourRecord.objects.order_by(field).values_list(field)
    rows = groups.annotate(average=Avg("percent"))
    return [(name, round(average)) for name, average in rows]


def dashboard_stats(user):
    bookings = list(user.bookings.filter(cancelled=False))
    by_hour = average_by("hour")
    by_area = sorted(average_by("area__name"), key=lambda row: -row[1])
    return {
        "count": len(bookings),
        "hours": sum(booking.hours for booking in bookings),
        "spent": sum(booking.price for booking in bookings),
        "hour_chart": {
            "labels": [f"{hour}:00" for hour, _ in by_hour],
            "values": [average for _, average in by_hour],
        },
        "area_chart": {
            "labels": [name for name, _ in by_area],
            "values": [average for _, average in by_area],
        },
    }
