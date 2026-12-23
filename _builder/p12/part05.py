from kit import RUN
from text import K

def code(o):
    o.write(K.M, '''
from django.db import models


class Skill(models.Model):
    name = models.CharField(max_length=60, unique=True)
    category = models.CharField(max_length=60, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class ProjectIdea(models.Model):
    TOPICS = [
        ("web", "Web"), ("mobile", "Mobile apps"), ("ai", "AI and data"),
        ("games", "Games"), ("health", "Health"), ("education", "Education"),
        ("green", "Environment"),
    ]
    title = models.CharField(max_length=120)
    topic = models.CharField(max_length=20, choices=TOPICS)
    summary = models.TextField(help_text="What will you build, and who will use it?")
    skills = models.ManyToManyField(
        Skill, related_name="ideas", verbose_name="Skills needed")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title
''')
    o.run("manage.py", "makemigrations", "teams")

LESSON = dict(
    title="Models and migrations",
    goal="Create database tables for skills and project ideas, and connect them with each other.",
    outcomes=["Write a Django model", "Connect two tables with a ManyToManyField", "Create and apply migrations"],
    analogy="A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved object is one new row.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("ManyToManyField", "One idea needs many skills, and one skill is needed by many ideas."),
              ("Migration", "A saved list of database changes that Django can apply.")],
    code=[("teams/models.py", "class Skill", 9, "The Skill table", ["`unique=True` stops two skills with the same name.", "`blank=True` means the field may be empty.", "`__str__` gives the object a readable name."]),
          ("teams/models.py", "class ProjectIdea", 12, "The ProjectIdea table", ["`choices` allows only the listed topics.", "`TextField` has no small length limit.", "`ManyToManyField` links an idea with many skills."])],
    run=RUN[:2] + ["python manage.py shell"],
    build=["Write both classes in `teams/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and type `Skill.objects.create(name=\"Python\")`.", "Type `Skill.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying teams.0001_initial... OK`", "The shell shows `<QuerySet [<Skill: Python>]>`", "The website itself looks the same today"],
    mistakes=[("`no such table: teams_skill`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `teams` is in `INSTALLED_APPS` and the file is saved."),
              ("`UNIQUE constraint failed`", "A skill with that name already exists.")],
    task=["Create a Skill model with name and category.", "Create a ProjectIdea model with title, topic, summary, skills and created date.", "Make and apply the migrations.", "Add three skills using the Django shell."],
    done=["The migration file exists", "Skill.objects.count() returns 3"],
    extra="In the shell, create one idea and connect two skills with idea.skills.add(skill1, skill2).",
    quiz=[("What does one model class become?", "One database table."),
          ("When do we use a ManyToManyField?", "When both sides can have many of the other, like ideas and skills."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database.")])
