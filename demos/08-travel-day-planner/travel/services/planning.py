"""Makes one full plan and saves it."""
from travel.models import Plan

from .ai import get_tips
from .planner import plan_trip


def save_plan(trip):
    result = plan_trip(trip)
    tips, source = get_tips(trip.city, result["stops"])
    return Plan.objects.create(trip=trip, tips=tips, tips_source=source, **result)
