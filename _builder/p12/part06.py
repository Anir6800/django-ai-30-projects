from kit import RUN, HOST
from text import K

def code(o):
    o.write("teams/admin.py", '''
from django.contrib import admin

from .models import ProjectIdea, Skill


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ["name", "category"]
    list_filter = ["category"]
    search_fields = ["name"]


@admin.register(ProjectIdea)
class ProjectIdeaAdmin(admin.ModelAdmin):
    list_display = ["title", "topic", "created_at"]
    list_filter = ["topic"]
    search_fields = ["title", "summary"]
    filter_horizontal = ["skills"]
''')
    o.write("teams/management/__init__.py", "")
    o.write("teams/management/commands/__init__.py", "")
    o.write(K.SEED, '''
"""Adds sample skills and project ideas. Safe to run many times."""
from django.core.management.base import BaseCommand

from teams.models import ProjectIdea, Skill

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


class Command(BaseCommand):
    help = "Add sample skills and project ideas"

    def handle(self, *args, **options):
        for category, names in SKILLS.items():
            for name in names:
                Skill.objects.get_or_create(name=name, defaults={"category": category})
        for title, topic, skills, summary in IDEAS:
            idea, _ = ProjectIdea.objects.get_or_create(
                title=title, defaults={"topic": topic, "summary": summary}
            )
            idea.skills.set(Skill.objects.filter(name__in=skills))
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Skill.objects.count()} skills, {ProjectIdea.objects.count()} ideas"
        ))
''')

LESSON = dict(
    title="Admin panel and sample data",
    goal="Manage your data in Django's admin panel and fill the database with one command.",
    outcomes=["Create an admin user", "Register models in the admin", "Write a custom management command"],
    analogy="The admin panel is the staff room of your website. Visitors never see it, but staff can add, change and remove data there.",
    concepts=[("Admin site", "A ready website from Django for managing your tables."),
              ("Superuser", "A user who can do everything in the admin."),
              ("Management command", "Your own `python manage.py something` command.")],
    code=[("teams/admin.py", "@admin.register(ProjectIdea)", 6, "Show ideas in the admin", ["`list_display` chooses the columns.", "`list_filter` adds a filter on the right.", "`filter_horizontal` makes choosing many skills easy."]),
          (K.SEED, "def handle", 9, "Add the sample data", ["`handle` runs when you call the command.", "`get_or_create` avoids duplicate rows.", "`skills.set` connects the idea with its skills."])],
    run=RUN[:3] + ["python manage.py createsuperuser", RUN[3]],
    open=f"{HOST}/admin/",
    build=["Register both models in `teams/admin.py`.", "Create the folders `teams/management/commands/`, each with an empty `__init__.py`.", "Write `seed_demo.py`.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 24 skills, 6 ideas`", "Skills and Project ideas are listed in the admin", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("Models are missing in the admin", "Register them in `admin.py` and restart the server.")],
    task=["Register Skill and ProjectIdea in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds skills and ideas.", "Add one more idea from the admin panel."],
    done=["You can search skills in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Add 5 more skills from your own field to the sample data.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("What does list_display control?", "The columns shown in the admin list.")])
