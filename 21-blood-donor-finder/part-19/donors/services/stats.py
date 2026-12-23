"""Numbers for the dashboard."""
from collections import Counter

from django.utils import timezone

from donors.models import BloodGroup, ContactRequest, Donor

from .matching import can_donate_by


def dashboard_stats(user):
    today = timezone.localdate()
    listed = Donor.objects.visible_to(user).filter(available=True)
    ready = Counter(donor.blood_group for donor in listed if can_donate_by(donor, today))
    requests = ContactRequest.objects.filter(need__owner=user)
    answers = Counter(requests.values_list("status", flat=True))
    return {
        "ready": sum(ready.values()),
        "needs": user.needs.count(),
        "accepted": answers["accepted"],
        "group_chart": {
            "labels": BloodGroup.values,
            "values": [ready[group] for group in BloodGroup.values],
        },
        "answer_chart": {
            "labels": ["Waiting", "Accepted", "Declined"],
            "values": [answers["pending"], answers["accepted"], answers["declined"]],
        },
    }
