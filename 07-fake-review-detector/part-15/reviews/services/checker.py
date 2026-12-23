"""Runs one full check and saves it."""
from reviews.models import Check, Review

from .ai import get_opinion
from .model import join_scores, predict
from .rules import add_points, find_signs


def run_check(user, review):
    others = Review.objects.visible_to(user).exclude(pk=review.pk)
    texts = others.values_list("text", flat=True)[:500]
    signs = find_signs(review.text, review.rating, texts)
    rule_score, model_score = add_points(signs), predict(review.text)
    opinion, source = get_opinion(review, signs)
    return Check.objects.create(
        owner=user, review=review, signs=signs,
        rule_score=rule_score, model_score=model_score,
        score=join_scores(rule_score, model_score),
        opinion=opinion, opinion_source=source,
    )
