from common import *


def code(o):
    o.write(M, '''
from django.db import models


class Snippet(models.Model):
    title = models.CharField(max_length=120)
    goal = models.CharField(
        "what should it do?", max_length=200, blank=True,
        help_text="Optional. Example: find the average of three marks",
    )
    code = models.TextField("Python code")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title
''')
    o.run("manage.py", "makemigrations", APP)


LESSON = dict(
    title="Models and migrations",
    goal="Create a database table that stores short Python programs, called snippets.",
    outcomes=["Write a Django model", "Choose the right field types", "Create and apply migrations"],
    analogy="A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved snippet is one new row.",
    concepts=[("Snippet", "A short piece of code. Our app saves snippets as plain text."),
              ("Field", "One column, such as short text, long text or a date."),
              ("Migration", "A saved list of database changes that Django can apply.")],
    code=[(M, "class Snippet", 8, "The fields of a snippet", ["`blank=True` means the goal may be empty.", "`help_text` is shown under the field in a form.", "`TextField` keeps the code with all its lines."]),
          (M, "class Meta", 5, "Order and name", ["The minus sign sorts newest first.", "`__str__` gives each snippet a readable name."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py shell"],
    build=["Write the `Snippet` class in `codehelper/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and create one snippet with `Snippet.objects.create(...)`.", "Type `Snippet.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying codehelper.0001_initial... OK`", "The shell shows `<Snippet: Hello>`", "The website itself looks the same today"],
    mistakes=[("`no such table: codehelper_snippet`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `codehelper` is in `INSTALLED_APPS` and the file is saved."),
              ("Quotes give an error in the shell", "Use double quotes outside and single quotes inside: `\"print('Hello')\"`.")],
    task=["Create a Snippet model with title, goal, code and created date.", "Make the goal optional.", "Make and apply the migration.", "Add three snippets using the Django shell."],
    done=["The migration file exists", "Snippet.objects.count() returns 3"],
    extra="In the shell, find all snippets that contain the word print using code__contains.",
    quiz=[("What does one model class become?", "One database table."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database."),
          ("What is __str__ for?", "It gives a readable name to the object.")])
code, LESSON = part(code, LESSON)
