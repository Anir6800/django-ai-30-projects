"""Runs one full analysis and saves it."""
from analyzer.models import Analysis, Skill

from .ai import get_advice
from .matcher import compare


def run_analysis(user, resume, job):
    result = compare(resume.text, job.description, Skill.objects.all())
    advice, source = get_advice(job.title, result)
    return Analysis.objects.create(
        owner=user, resume=resume, job=job,
        advice=advice, advice_source=source, **result,
    )


def renew_advice(analysis):
    """Asks Gemini again and keeps the old plan when there is still no answer."""
    result = {"matched": analysis.matched, "missing": analysis.missing}
    advice, source = get_advice(analysis.job.title, result)
    if source == "gemini":
        analysis.advice, analysis.advice_source = advice, source
        analysis.save()
    return source == "gemini"
