from common import *


def code(o):
    o.write(M, '''
from django.db import models


class Draft(models.Model):
    title = models.CharField(max_length=120)
    text = models.TextField("your text")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title
''')
    o.run("manage.py", "makemigrations", APP)


LESSON = dict(
    title="Models and migrations",
    goal="Create a database table that stores the texts a student wants to improve.",
    outcomes=["Write a Django model", "Choose the right field types", "Create and apply migrations"],
    analogy="A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved draft is one new row.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("Field", "One column, such as short text, long text or a date."),
              ("Migration", "A saved list of database changes that Django can apply.")],
    code=[(M, "class Draft", 4, "The fields of a draft", ["`CharField` is for short text with a limit.", "`TextField` has no small length limit.", "`auto_now_add` saves the time automatically."]),
          (M, "class Meta", 5, "Order and name", ["The minus sign sorts newest first.", "`__str__` gives each draft a readable name."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py shell"],
    build=["Write the `Draft` class in `writer/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and create one draft with `Draft.objects.create(...)`.", "Type `Draft.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying writer.0001_initial... OK`", "The shell shows `<Draft: First draft>`", "The website itself looks the same today"],
    mistakes=[("`no such table: writer_draft`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `writer` is in `INSTALLED_APPS` and the file is saved."),
              ("`name 'Draft' is not defined`", "Run `from writer.models import Draft` in the shell first.")],
    task=["Create a Draft model with title, text and created date.", "Sort the drafts by newest first.", "Make and apply the migration.", "Add three drafts using the Django shell."],
    done=["The migration file exists", "Draft.objects.count() returns 3"],
    extra="In the shell, find all drafts whose title starts with F using title__startswith.",
    quiz=[("What does one model class become?", "One database table."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database."),
          ("What is __str__ for?", "It gives a readable name to the object.")])
code, LESSON = part(code, LESSON)
