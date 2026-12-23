def code(o):
    o.write("lectures/models.py", '''
from django.db import models


class Subject(models.Model):
    name = models.CharField(max_length=60, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Lecture(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    title = models.CharField(max_length=120)
    transcript = models.TextField(help_text="The words of the lecture as text")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title
''')
    o.run("manage.py", "makemigrations", "lectures")

LESSON = dict(
    title="Models and migrations",
    goal="Create database tables for subjects and lectures using Python classes.",
    outcomes=["Write a Django model", "Link two tables with a ForeignKey", "Create and apply migrations"],
    analogy="A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved object is one new row.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("ForeignKey", "A link to another table. Many lectures belong to one subject."),
              ("Migration", "A saved list of database changes that Django can apply.")],
    code=[("lectures/models.py", "class Subject", 5, "The Subject table", ["`unique=True` stops two subjects with the same name.", "`ordering` sorts the subjects by name."]),
          ("lectures/models.py", "class Lecture", 8, "The Lecture table", ["`TextField` has no small length limit.", "`auto_now_add` saves the time automatically.", "The minus sign sorts newest first."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py shell"],
    build=["Write both classes in `lectures/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and type `Subject.objects.create(name=\"Physics\")`.", "Type `Subject.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying lectures.0001_initial... OK`", "The shell shows `<QuerySet [<Subject: Physics>]>`", "The website itself looks the same today"],
    mistakes=[("`no such table: lectures_subject`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `lectures` is in `INSTALLED_APPS` and the file is saved."),
              ("`UNIQUE constraint failed`", "A subject with that name already exists.")],
    task=["Create a Subject model with a unique name.", "Create a Lecture model with subject, title, transcript and created date.", "Make and apply the migrations.", "Add three subjects using the Django shell."],
    done=["The migration file exists", "Subject.objects.count() returns 3"],
    extra="In the shell, add one lecture to a subject and print lecture.subject.name.",
    quiz=[("What does one model class become?", "One database table."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database."),
          ("What does a ForeignKey do?", "It links a row to one row of another table.")])
