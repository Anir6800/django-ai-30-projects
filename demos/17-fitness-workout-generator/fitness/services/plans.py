"""Saves a week and marks workouts as done."""
from django.utils import timezone

from fitness.models import Exercise, Plan

from .ai import get_tips
from .planner import build_week


def save_plan(user):
    exercises = Exercise.objects.visible_to(user)
    tips, source = get_tips(user.profile)
    return Plan.objects.create(
        user=user, goal=user.profile.goal, tips=tips, source=source,
        week=build_week(user.profile, exercises),
    )


def mark_done(plan, number, effort):
    """Saves one workout. Marking the same day again only changes the effort."""
    day = plan.week[number]
    if not day["steps"]:
        raise ValueError("This is a rest day. Enjoy it.")
    log, _ = plan.logs.update_or_create(
        day=number, defaults={"effort": effort},
        create_defaults={
            "effort": effort, "minutes": day["minutes"], "date": timezone.localdate()},
    )
    return log
