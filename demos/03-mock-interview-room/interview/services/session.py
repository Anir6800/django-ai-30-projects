"""Starts an interview, finds the next question and saves the result."""
import random

from django.utils import timezone

from interview.models import Answer, Interview

from .ai import get_feedback
from .scorer import review

QUESTIONS_PER_INTERVIEW = 5


def start_interview(user, role, questions):
    questions = list(questions)
    count = min(QUESTIONS_PER_INTERVIEW, len(questions))
    chosen = random.sample(questions, count)  # random, without repeating
    interview = Interview.objects.create(owner=user, role=role)
    Answer.objects.bulk_create([
        Answer(interview=interview, number=number,
               question_text=question.text, key_points=question.key_points)
        for number, question in enumerate(chosen, start=1)
    ])
    return interview


def next_answer(interview):
    return interview.answers.filter(answered=False).first()


def finish_interview(interview):
    """Marks all answers, gets feedback once and saves everything."""
    answers = list(interview.answers.all())
    result = review(answers)
    for answer, marks in zip(answers, result["answers"]):
        for name in ["score", "found", "missed", "words", "fillers"]:
            setattr(answer, name, marks[name])
        answer.save()
    interview.score = result["score"]
    interview.feedback, interview.feedback_source = get_feedback(interview.role, result)
    interview.finished_at = timezone.now()
    interview.save()
