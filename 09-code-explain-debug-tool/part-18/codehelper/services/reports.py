"""Runs one full check and saves it. The code itself is never run."""
from codehelper.models import Report

from .ai import get_explanation
from .checker import check_code, health_score


def run_report(user, snippet):
    tree, problems = check_code(snippet.code)
    explanation, source = get_explanation(snippet.code, tree, problems)
    return Report.objects.create(
        owner=user, snippet=snippet, code=snippet.code,
        score=health_score(problems), problems=problems,
        explanation=explanation, source=source,
    )
