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
