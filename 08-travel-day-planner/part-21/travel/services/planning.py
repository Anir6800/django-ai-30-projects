"""Makes one full plan and saves it."""
from travel.models import Plan

from .ai import make_plan


def save_plan(trip):
    plan, source = make_plan(trip)
    return Plan.objects.create(trip=trip, source=source, **plan)
