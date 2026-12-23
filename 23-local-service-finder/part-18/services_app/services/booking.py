"""The steps of a booking: requested -> accepted -> completed -> reviewed."""
from django.utils import timezone

from services_app.models import Booking

Status = Booking.Status

# Who may change what: (who, old status) -> allowed new statuses.
ALLOWED = {
    ("provider", Status.REQUESTED): [Status.ACCEPTED, Status.DECLINED],
    ("customer", Status.REQUESTED): [Status.CANCELLED],
    ("customer", Status.ACCEPTED): [Status.CANCELLED, Status.COMPLETED],
}


def is_busy(provider, date, hour):
    active = [Status.REQUESTED, Status.ACCEPTED, Status.COMPLETED]
    return provider.bookings.filter(date=date, hour=hour, status__in=active).exists()


def first_status(provider):
    """Sample providers have no account, so they say yes at once for practice."""
    return Status.REQUESTED if provider.owner else Status.ACCEPTED


def next_steps(booking, user):
    """The statuses this user may choose now."""
    who = "customer" if user == booking.customer else "provider"
    steps = ALLOWED.get((who, booking.status), [])
    if booking.date > timezone.localdate():  # work in the future cannot be finished
        steps = [step for step in steps if step != Status.COMPLETED]
    return steps


def can_review(booking, user):
    done = booking.status == Status.COMPLETED
    return done and user == booking.customer and not hasattr(booking, "review")
