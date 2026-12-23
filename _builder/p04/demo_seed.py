from django.contrib.auth.models import User
from lectures.models import Lecture
from lectures.services.study import check_quiz, create_notes

user = User.objects.create_user("demo", password="demo-pass-123")
for title, wrong in [("How the internet sends data", 3), ("Newton's laws of motion", 2),
                     ("What an operating system does", 1), ("Photosynthesis in plants", 1)]:
    notes = create_notes(user, Lecture.objects.get(title=title))
    answers = ["No idea" if i < wrong else q["answer"] for i, q in enumerate(notes.questions)]
    check_quiz(notes, answers)
create_notes(user, Lecture.objects.get(title="Supply and demand"))
