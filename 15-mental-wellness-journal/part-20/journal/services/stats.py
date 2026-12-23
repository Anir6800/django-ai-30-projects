"""Numbers for the dashboard. There are no goals and no scores to reach."""
from collections import Counter, defaultdict
from datetime import timedelta

from .patterns import average

WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def dashboard_stats(user, today):
    entries = list(user.entries.filter(date__gt=today - timedelta(days=30), date__lte=today))
    by_day, by_weekday = defaultdict(list), defaultdict(list)
    for entry in entries:
        by_day[entry.date].append(entry.mood)
        by_weekday[entry.date.weekday()].append(entry.mood)
    names = Counter(name for entry in entries for name in entry.feeling_names())
    return {
        "count": len(entries),
        "average": average(entry.mood for entry in entries),
        "feeling": names.most_common(1)[0][0] if names else "None",
        "day_chart": {
            "labels": [f"{day:%d %b}" for day in sorted(by_day)],
            "values": [average(by_day[day]) for day in sorted(by_day)],
        },
        "weekday_chart": {
            "labels": WEEKDAYS,
            "values": [average(by_weekday[number]) for number in range(7)],
        },
    }
