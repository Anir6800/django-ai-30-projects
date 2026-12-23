from pathlib import Path
from django.contrib.auth.models import User
from interview.models import Answer, Interview, Question, Role
from interview.services.session import finish_interview

user = User.objects.create_user("demo", password="demo-pass-123")
known = dict(line.split(" :: ") for line in Path("samples/sample_answers.txt").read_text().strip().splitlines())
other = {
    "Data Analyst": "I would clean the data, remove duplicate rows, compare a sample with the source and make a chart with the average.",
    "HR Round": "I am a computer student. I actually made two projects with my team, and I want to learn more skills and help the company.",
}
for role_name in ["HR Round", "Data Analyst", "Python Developer", "Python Developer"]:
    role = Role.objects.get(name=role_name)
    count = user.interviews.count()
    interview = Interview.objects.create(owner=user, role=role)
    questions = Question.objects.filter(role=role).order_by("id")[count:count + 5]
    for number, question in enumerate(questions, start=1):
        Answer.objects.create(
            interview=interview, number=number, question_text=question.text, key_points=question.key_points,
            text=known.get(question.text, other.get(role_name, "")), answered=True)
    finish_interview(interview)
