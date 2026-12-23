"""Finds the planned meals of one week."""
from datetime import date, timedelta

from django.utils import timezone

from .shopping import combine


def week_start(text):
    """Monday of the given week. Wrong or missing text means this week."""
    try:
        day = date.fromisoformat(text)
        if not 2000 <= day.year <= 2100:
            raise ValueError
    except ValueError:
        day = timezone.localdate()
    return day - timedelta(days=day.weekday())


def week_meals(user, start):
    meals = user.planned_meals.filter(date__range=[start, start + timedelta(days=6)])
    return meals.select_related("recipe").prefetch_related("recipe__ingredients")


def week_plan(user, start):
    meals = list(week_meals(user, start))
    days = [start + timedelta(days=n) for n in range(7)]
    return {
        "start": start,
        "previous": start - timedelta(days=7),
        "next": start + timedelta(days=7),
        "days": [(day, [meal for meal in meals if meal.date == day]) for day in days],
        "items": combine(meals),
    }
