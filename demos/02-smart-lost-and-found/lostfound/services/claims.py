"""Creates a claim and saves the best match score with it."""
from lostfound.models import Claim

from .matcher import compare


def best_score(user, item):
    """The best score between this item and the user's own reports of the other kind."""
    scores = [0]
    for mine in user.items.filter(returned=False).exclude(kind=item.kind).select_related("place"):
        lost, found = (mine, item) if mine.kind == "lost" else (item, mine)
        scores.append(compare(lost, found)["score"])
    return max(scores) or None


def make_claim(user, item, message):
    return Claim.objects.create(
        item=item, claimant=user, message=message, score=best_score(user, item)
    )
