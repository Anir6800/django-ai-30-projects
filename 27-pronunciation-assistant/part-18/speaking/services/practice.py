"""Checks one attempt and saves it."""
from speaking.models import Attempt

from .ai import get_tip
from .compare import compare


def save_attempt(user, phrase, said, by_voice=False):
    result = compare(phrase.text, said)
    tip, source = get_tip(phrase, result)
    return Attempt.objects.create(
        owner=user, phrase=phrase, said=said, by_voice=by_voice,
        tip=tip, tip_source=source, **result,
    )
