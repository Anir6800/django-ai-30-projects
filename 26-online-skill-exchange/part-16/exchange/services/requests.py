"""Rules for requests and chat. The web pages and the API both use this file."""
from django.db.models import Q

from exchange.models import ExchangeRequest, Message

from .matcher import score_person


class RequestError(Exception):
    """A problem we can explain to the user."""


def requests_of(user):
    mine = Q(sender__user=user) | Q(receiver__user=user)
    return ExchangeRequest.objects.filter(mine).select_related("sender", "receiver")


def send_request(me, person, text):
    pair = Q(sender=me, receiver=person) | Q(sender=person, receiver=me)
    if ExchangeRequest.objects.filter(pair).exists():
        raise RequestError("There is already a request between you two.")
    match = score_person(me, person)
    if not match["i_teach"] and not match["they_teach"]:
        raise RequestError("You have no skills to swap with this student.")
    exchange = ExchangeRequest.objects.create(
        sender=me, receiver=person, score=match["score"],
        sender_teaches=match["i_teach"], receiver_teaches=match["they_teach"],
    )
    Message.objects.create(exchange=exchange, author=me, text=text)
    return exchange


def change_status(exchange, user, action):
    """Only the receiver answers. Both sides can close an accepted exchange."""
    if exchange.status == "pending" and exchange.receiver.user == user:
        new = {"accept": "accepted", "decline": "declined"}.get(action)
    elif exchange.status == "accepted" and action == "close":
        new = "closed"
    else:
        new = None
    if new is None:
        raise RequestError("This action is not possible now.")
    exchange.status = new
    exchange.save(update_fields=["status"])
