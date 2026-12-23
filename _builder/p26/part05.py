from kit import RUN
from text import K

def code(o):
    o.write(K.M, '''
from django.db import models


class Skill(models.Model):
    CATEGORIES = [
        ("language", "Languages"), ("art", "Music and art"), ("tech", "Technology"),
        ("life", "Home and life"), ("sport", "Sports and games"),
    ]
    name = models.CharField(max_length=60, unique=True)
    category = models.CharField(max_length=20, choices=CATEGORIES)
    description = models.TextField(help_text="What will the learner be able to do?")
    first_session = models.CharField(
        max_length=200, blank=True,
        help_text="A simple plan for the first hour. Example: learn three chords",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name
''')
    o.run("manage.py", "makemigrations", "exchange")

LESSON = dict(
    title="Models and migrations",
    goal="Create a database table for the skills that students can teach and learn.",
    outcomes=["Write a Django model", "Choose the right field types", "Create and apply migrations"],
    analogy="A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved object is one new row.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("Choices", "A fixed list of allowed values, such as our five categories."),
              ("Migration", "A saved list of database changes that Django can apply.")],
    code=[("exchange/models.py", "name = models", 8, "The columns", ["`unique=True` stops two skills with the same name.", "`TextField` has no small length limit.", "`blank=True` means the field may be empty."]),
          ("exchange/models.py", "class Meta", 5, "Order and name", ["`ordering` sorts the skills from A to Z.", "`__str__` gives the object a readable name."])],
    run=RUN[:2] + ["python manage.py shell"],
    build=["Write the class in `exchange/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and type `Skill.objects.create(name=\"Guitar\")`.", "Type `Skill.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying exchange.0001_initial... OK`", "The shell shows `<QuerySet [<Skill: Guitar>]>`", "The website itself looks the same today"],
    mistakes=[("`no such table: exchange_skill`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `exchange` is in `INSTALLED_APPS` and the file is saved."),
              ("`UNIQUE constraint failed`", "A skill with that name already exists.")],
    task=["Create a Skill model with name, category, description and first session.", "Allow only five fixed categories.", "Make and apply the migrations.", "Add three skills using the Django shell."],
    done=["The migration file exists", "Skill.objects.count() returns 3"],
    extra="In the shell, find all skills whose name starts with G using name__startswith.",
    quiz=[("What does one model class become?", "One database table."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database."),
          ("What is __str__ for?", "It gives a readable name to the object.")])
