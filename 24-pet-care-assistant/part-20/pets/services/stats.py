"""Numbers for the dashboard."""
from collections import Counter
from datetime import timedelta

from django.utils import timezone

from pets.models import CareLog, Kind, Reminder

DAYS = 14


def dashboard_stats(user):
    now = timezone.now()
    first_day = timezone.localdate() - timedelta(days=DAYS - 1)
    days = [first_day + timedelta(days=number) for number in range(DAYS)]
    logs = CareLog.objects.filter(pet__owner=user, done_at__date__gte=first_day)
    by_day = Counter(timezone.localtime(log.done_at).date() for log in logs)
    by_kind = Counter(log.kind for log in logs)
    waiting = Reminder.objects.filter(pet__owner=user, done=False)
    return {
        "pets": user.pets.count(),
        "overdue": waiting.filter(due_at__lt=now).count(),
        "done": len(logs),
        "day_chart": {
            "labels": [f"{day:%d %b}" for day in days],
            "values": [by_day[day] for day in days],
        },
        "kind_chart": {
            "labels": Kind.labels,
            "values": [by_kind[value] for value in Kind.values],
        },
    }
