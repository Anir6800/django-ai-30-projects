"""Asking a donor for help."""
from donors.models import ContactRequest, Donor

from .ai import demo_message
from .matching import find_donors


def matches_for(need):
    """Donors this need may contact. The owner's own profile is left out."""
    donors = Donor.objects.visible_to(need.owner).filter(available=True)
    return find_donors(need, donors.exclude(owner=need.owner).select_related("area"))


def ask_donor(need, donor):
    """Returns the request. Asking twice does not create a second one."""
    status = ContactRequest.Status.PENDING
    if donor.owner is None:
        # Sample donors have no account, so they say yes at once for practice.
        status = ContactRequest.Status.ACCEPTED
    request, _ = ContactRequest.objects.get_or_create(need=need, donor=donor, defaults={
        "message": need.message or demo_message(need), "status": status,
    })
    return request
