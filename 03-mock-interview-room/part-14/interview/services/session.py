"""Starts an interview and finds the next question."""
import random

from interview.models import Answer, Interview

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
