"""Adds sample skills and project ideas. Safe to run many times."""
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from teams.models import Profile, ProjectIdea, Skill

SKILLS = {
    "Programming": ["Python", "Java", "JavaScript", "C++", "SQL"],
    "Web and apps": ["HTML and CSS", "React", "Django", "Android", "REST APIs"],
    "Data and AI": ["Machine Learning", "Data Analysis", "Charts", "Excel"],
    "Design": ["UI Design", "Graphic Design", "Video Editing"],
    "Hardware": ["Arduino", "Sensors"],
    "Teamwork": ["Writing", "Public Speaking", "Planning", "Testing", "Git"],
}

IDEAS = [
    ("Library Seat Tracker", "web", ["Django", "SQL", "HTML and CSS", "UI Design", "Testing"],
     "A website that shows how many library seats are free on each floor, so nobody walks there for nothing."),
    ("Canteen Queue App", "mobile", ["Android", "Java", "UI Design", "REST APIs"],
     "Students order lunch before the break and collect it when their number is ready."),
    ("Plant Watering Helper", "green", ["Arduino", "Sensors", "C++", "Writing"],
     "A small device checks the soil in the college garden and shows which plants need water."),
    ("Exam Stress Quiz Game", "games", ["JavaScript", "React", "Graphic Design", "Testing"],
     "Short quiz rounds with friends that make exam revision less boring."),
    ("Bus Delay Predictor", "ai", ["Python", "Machine Learning", "Data Analysis", "Charts"],
     "Collect the arrival times of the college bus for a month and predict tomorrow's delay."),
    ("Notes for First Years", "education", ["Writing", "Video Editing", "HTML and CSS", "Planning"],
     "Seniors share short notes and videos for the subjects that first-year students find hard."),
]

# Invented students. They have no password, so nobody can log in as them.
STUDENTS = [
    ("Meera Sample", "Second year, IT", ["UI Design", "Graphic Design", "HTML and CSS"],
     ["web", "education"], ["mon", "wed", "sat"]),
    ("Arjun Sample", "Third year, Computer", ["Django", "Python", "SQL", "Git"],
     ["web", "ai"], ["tue", "sat", "sun"]),
    ("Fatima Sample", "Second year, Computer", ["Testing", "Writing", "SQL", "Planning"],
     ["education", "health"], ["wed", "fri", "sat"]),
    ("Karan Sample", "Third year, IT", ["Android", "Java", "REST APIs"],
     ["mobile", "games"], ["mon", "thu", "sun"]),
    ("Divya Sample", "Final year, Data Science", ["Machine Learning", "Python", "Data Analysis", "Charts"],
     ["ai", "health"], ["sat", "sun"]),
    ("Joseph Sample", "Second year, Electronics", ["Arduino", "Sensors", "C++"],
     ["green", "games"], ["tue", "thu", "sat"]),
    ("Nila Sample", "First year, Computer", ["JavaScript", "React", "HTML and CSS", "Git"],
     ["web", "games"], ["wed", "sat", "sun"]),
    ("Rohan Sample", "Third year, Management", ["Public Speaking", "Planning", "Excel", "Video Editing"],
     ["education", "green"], ["mon", "fri"]),
]


class Command(BaseCommand):
    help = "Add sample skills, project ideas and students"

    def handle(self, *args, **options):
        for category, names in SKILLS.items():
            for name in names:
                Skill.objects.get_or_create(name=name, defaults={"category": category})
        for title, topic, skills, summary in IDEAS:
            idea, _ = ProjectIdea.objects.get_or_create(
                title=title, owner=None, defaults={"topic": topic, "summary": summary}
            )
            idea.skills.set(Skill.objects.filter(name__in=skills))
        for number, (name, course, skills, interests, days) in enumerate(STUDENTS, start=1):
            user, created = User.objects.get_or_create(username=f"sample_{number}")
            if created:
                user.set_unusable_password()
                user.save()
            profile, _ = Profile.objects.update_or_create(user=user, defaults={
                "name": name, "course": course, "interests": interests, "free_days": days,
                "contact": f"90000 0000{number}", "is_open": True,
            })
            profile.skills.set(Skill.objects.filter(name__in=skills))
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Skill.objects.count()} skills, "
            f"{ProjectIdea.objects.filter(owner=None).count()} ideas, {len(STUDENTS)} sample students"
        ))
