"""Numbers for the dashboard."""
from collections import Counter

from teams.models import Invite, Profile


def dashboard_stats(user):
    ideas = user.ideas.prefetch_related("skills")
    invites = Invite.objects.filter(idea__owner=user)
    by_status = Counter(invites.values_list("status", flat=True))

    # Skills that my ideas still miss, and how many open students have each one.
    missing = Counter(name for idea in ideas for name in idea.missing_skills())
    skills = [name for name, _ in missing.most_common(6)]
    people = Counter(
        Profile.objects.filter(is_open=True).exclude(user=user)
        .values_list("skills__name", flat=True)
    )
    return {
        "ideas": len(ideas),
        "invites": sum(by_status.values()),
        "teammates": by_status["accepted"],
        "status_chart": {
            "labels": [label for _, label in Invite.STATUSES],
            "values": [by_status[key] for key, _ in Invite.STATUSES],
        },
        "skill_chart": {"labels": skills, "values": [people[name] for name in skills]},
    }
