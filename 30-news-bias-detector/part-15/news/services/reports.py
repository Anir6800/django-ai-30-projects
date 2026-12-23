"""Checks a story and saves the report."""
from news.models import Report

from . import signs
from .ai import get_summary


def create_report(user, article, use_ai):
    points, source = get_summary(article.text, use_ai)
    pieces = signs.split_signs(article.text)
    found = [piece for piece in pieces if piece["kind"]]
    return Report.objects.create(
        owner=user, article=article, points=points, source=source, pieces=pieces,
        counts=signs.count_kinds(found),
        rate=signs.signs_per_100_words(len(found), article.text),
    )
