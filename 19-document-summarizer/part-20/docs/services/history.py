"""Creates and saves a summary."""
from docs.models import Summary

from .ai import get_summary
from .summary import count_words


def create_summary(user, document, length, use_ai):
    result, source = get_summary(document.text, length, use_ai)
    return Summary.objects.create(
        owner=user, document=document, length=length, source=source,
        words_before=len(document.text.split()),
        words_after=count_words(result["points"]),
        **result,
    )
