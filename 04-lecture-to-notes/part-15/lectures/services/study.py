"""Creates and saves notes, and checks quiz answers."""
from lectures.models import NoteSet, QuizResult

from .ai import get_notes


def create_notes(user, lecture):
    notes, source = get_notes(lecture.transcript)
    return NoteSet.objects.create(owner=user, lecture=lecture, source=source, **notes)


def check_quiz(notes, answers):
    """answers has one text for every question, in the same order."""
    pairs = list(zip(notes.questions, answers))
    correct = sum(question["answer"] == answer for question, answer in pairs)
    score = round(100 * correct / len(pairs)) if pairs else 0
    return QuizResult.objects.create(notes=notes, answers=answers, score=score)
