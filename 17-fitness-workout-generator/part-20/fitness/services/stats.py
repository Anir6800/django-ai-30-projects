"""Numbers for the dashboard. No streaks, no calories and no targets."""
from collections import Counter
from datetime import timedelta

from fitness.models import Exercise, WorkoutLog


def dashboard_stats(user, today):
    first = today - timedelta(days=27)
    logs = list(WorkoutLog.objects.filter(
        plan__user=user, date__range=(first, today)).select_related("plan"))
    weeks, areas = [0, 0, 0, 0], Counter()
    for log in logs:
        weeks[(log.date - first).days // 7] += log.minutes
        for step in log.plan.week[log.day]["steps"]:
            areas[step.get("muscle")] += step["minutes"]  # warm-up has no area
    efforts = Counter(log.get_effort_display() for log in logs)
    starts = [first + timedelta(days=7 * number) for number in range(4)]
    return {
        "count": len(logs),
        "minutes": sum(weeks),
        "effort": efforts.most_common(1)[0][0] if efforts else "None",
        "week_chart": {"labels": [f"From {day:%d %b}" for day in starts], "values": weeks},
        "area_chart": {
            "labels": [label for key, label in Exercise.MUSCLES],
            "values": [areas[key] for key, label in Exercise.MUSCLES],
        },
    }
