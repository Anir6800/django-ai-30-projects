"""The rules for offers. Pages and the API use the same functions."""
from django.db import transaction

from market.models import Offer


class OfferError(Exception):
    """A rule we can explain to the user."""


def check_amount(product, amount):
    if not 1 <= amount <= product.price:
        raise OfferError(f"The offer must be between Rs 1 and Rs {product.price}.")


@transaction.atomic
def make_offer(buyer, product, amount):
    if product.owner is None or product.owner == buyer or product.status != "available":
        raise OfferError("You cannot make an offer on this product.")
    if product.offers.filter(buyer=buyer, status="open").exists():
        raise OfferError("You already have an open offer for this product.")
    check_amount(product, amount)
    offer = Offer.objects.create(product=product, buyer=buyer, amount=amount)
    offer.steps.create(sender=buyer, text=f"Offered Rs {amount}")
    return offer


def check_turn(offer, user):
    if offer.status != "open" or offer.next_person() != user:
        raise OfferError("It is not your turn to answer.")


@transaction.atomic
def counter(offer, user, amount):
    """Sends a new price back. Then the other person must answer."""
    check_turn(offer, user)
    check_amount(offer.product, amount)
    offer.amount = amount
    offer.waiting_for_seller = not offer.waiting_for_seller
    offer.save()
    offer.steps.create(sender=user, text=f"Asked for Rs {amount}")


@transaction.atomic
def accept(offer, user):
    check_turn(offer, user)
    if offer.product.status != "available":
        raise OfferError("This product is already reserved or sold.")
    set_status(offer, "accepted", "reserved")
    offer.steps.create(sender=user, text=f"Accepted Rs {offer.amount}")


@transaction.atomic
def close(offer, user):
    """Buyer or seller stops. A reserved product becomes available again."""
    if offer.status not in ("open", "accepted"):
        raise OfferError("This offer is already finished.")
    product_status = "available" if offer.status == "accepted" else offer.product.status
    set_status(offer, "closed", product_status)
    offer.steps.create(sender=user, text="Closed the offer")


@transaction.atomic
def pretend_pay(offer, user):
    """Practice only. No money moves and we never ask for card or UPI details."""
    if offer.buyer != user or offer.status != "accepted":
        raise OfferError("Only the buyer of an accepted offer can do this.")
    set_status(offer, "paid", "sold")
    offer.steps.create(sender=user, text=f"Practice payment of Rs {offer.amount}")
    offer.product.offers.filter(status="open").update(status="closed")


def set_status(offer, offer_status, product_status):
    offer.status = offer_status
    offer.save()
    offer.product.status = product_status
    offer.product.save(update_fields=["status"])
