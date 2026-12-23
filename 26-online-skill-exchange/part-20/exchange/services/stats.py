"""Numbers for the dashboard."""
from django.db.models import Count, Q

from .requests import requests_of


def count_people(skills, link, user):
    """How many other open students teach (or want) each skill."""
    others = Q(**{f"{link}__is_open": True}) & ~Q(**{f"{link}__user": user})
    rows = skills.annotate(people=Count(link, filter=others, distinct=True))
    return {"labels": [s.name for s in rows], "values": [s.people for s in rows]}


def dashboard_stats(user, profile):
    requests = requests_of(user)
    return {
        "requests": requests.count(),
        "active": requests.filter(status="accepted").count(),
        "messages": profile.message_set.count(),
        "learner_chart": count_people(profile.teaches.all(), "learners", user),
        "teacher_chart": count_people(profile.learns.all(), "teachers", user),
    }
