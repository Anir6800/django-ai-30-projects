from common import *


def code(o):
    api(o, ["id", "product", "rating", "text", "created_at"],
        ["id", "review", "score", "rule_score", "model_score", "signs", "opinion", "opinion_source", "created_at"],
        ["score", "rule_score", "model_score", "signs", "opinion", "opinion_source"],
        "from reviews.services.checker import run_check", "run_check(self.request.user, **serializer.validated_data)", "reviews", "checks")


LESSON = lesson18("reviews", "checks", "run_check", "a review number", "checks a review and saves the result")
code, LESSON = part(code, LESSON)
