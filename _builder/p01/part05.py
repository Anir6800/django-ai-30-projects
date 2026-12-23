def code(o):
    o.write("analyzer/models.py", '''
from django.db import models


class Skill(models.Model):
    name = models.CharField(max_length=60, unique=True)
    category = models.CharField(max_length=60, blank=True)
    aliases = models.CharField(
        max_length=200, blank=True,
        help_text="Other names, separated by commas. Example: js, es6",
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class JobDescription(models.Model):
    title = models.CharField(max_length=120)
    company = models.CharField(max_length=120, blank=True)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.title} at {self.company}" if self.company else self.title
''')
    o.run("manage.py", "makemigrations", "analyzer")

LESSON = dict(
    title="Models and migrations",
    goal="Create database tables for skills and job descriptions using Python classes.",
    outcomes=["Write a Django model", "Choose the right field types", "Create and apply migrations"],
    analogy="A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved object is one new row.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("Field", "One column, such as short text, long text or a date."),
              ("Migration", "A saved list of database changes that Django can apply.")],
    code=[("analyzer/models.py", "class Skill", 7, "The Skill table", ["`unique=True` stops two skills with the same name.", "`blank=True` means the field may be empty.", "`aliases` keeps short names such as js."]),
          ("analyzer/models.py", "class JobDescription", 11, "The JobDescription table", ["`TextField` has no small length limit.", "`auto_now_add` saves the time automatically.", "The minus sign sorts newest first."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py shell"],
    build=["Write both classes in `analyzer/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and type `Skill.objects.create(name=\"Python\")`.", "Type `Skill.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying analyzer.0001_initial... OK`", "The shell shows `<QuerySet [<Skill: Python>]>`", "The website itself looks the same today"],
    mistakes=[("`no such table: analyzer_skill`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `analyzer` is in `INSTALLED_APPS` and the file is saved."),
              ("`UNIQUE constraint failed`", "A skill with that name already exists.")],
    task=["Create a Skill model with name, category and aliases.", "Create a JobDescription model with title, company, description and created date.", "Make and apply the migrations.", "Add three skills using the Django shell."],
    done=["The migration file exists", "Skill.objects.count() returns 3"],
    extra="In the shell, find all skills whose name starts with P using name__startswith.",
    quiz=[("What does one model class become?", "One database table."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database."),
          ("What is __str__ for?", "It gives a readable name to the object.")])
