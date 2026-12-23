"""Sends invites. The web page and the API both use this file."""
from teams.models import Invite, Profile

from .matcher import score_person


class InviteError(Exception):
    """A problem we can explain to the user."""


def send_invite(idea, person, message):
    owner = Profile.objects.filter(user=idea.owner).first()
    if owner is None:
        raise InviteError("Please make your profile first.")
    if not person.is_open or person == owner:
        raise InviteError("This student cannot be invited.")
    if Invite.objects.filter(idea=idea, person=person).exists():
        raise InviteError("You have already invited this student.")
    match = score_person(person, owner, idea.missing_skills())
    return Invite.objects.create(
        idea=idea, person=person, message=message,
        score=match["score"], covers=match["covers"],
    )


def answer_invite(invite, accept):
    """An answered invite cannot be changed by mistake."""
    if invite.status == "pending":
        invite.status = "accepted" if accept else "declined"
        invite.save(update_fields=["status"])
