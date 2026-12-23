from kit import RUN
from text import K

def code(o):
    o.write(K.M, '''
from django.db import models


class Exercise(models.Model):
    MUSCLES = [
        ("legs", "Legs"), ("core", "Core"), ("upper", "Arms, chest and back"),
        ("cardio", "Heart and stamina"), ("stretch", "Stretching"),
    ]
    LEVELS = [(1, "Beginner"), (2, "Some experience"), (3, "Experienced")]
    EQUIPMENT = [
        ("none", "No equipment"), ("mat", "Mat"), ("band", "Resistance band"),
        ("dumbbell", "Dumbbells"),
    ]
    LIMITS = [("knee", "Knee"), ("back", "Back"), ("shoulder", "Shoulder"), ("wrist", "Wrist")]

    name = models.CharField(max_length=60)
    muscle = models.CharField(max_length=20, choices=MUSCLES)
    level = models.PositiveSmallIntegerField(choices=LEVELS, default=1)
    equipment = models.CharField(max_length=20, choices=EQUIPMENT, default="none")
    minutes = models.PositiveSmallIntegerField(default=4, help_text="Time with short breaks")
    low_impact = models.BooleanField("Low impact, no jumping", default=True)
    avoid_for = models.JSONField("Not good for a sore", default=list, blank=True)
    how_to = models.TextField("How to do it")

    class Meta:
        ordering = ["name", "id"]

    def __str__(self):
        return self.name

    def limit_names(self):
        return [label for key, label in self.LIMITS if key in self.avoid_for]
''')
    o.run("manage.py", "makemigrations", "fitness")

LESSON = dict(
    title="Models and migrations",
    goal="Create a database table for exercises, with the information we need to choose safe ones.",
    outcomes=["Write a Django model", "Choose the right field types", "Create and apply migrations"],
    analogy="A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved object is one new row.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("JSONField", "One field that stores a list, such as knee and back."),
              ("Migration", "A saved list of database changes that Django can apply.")],
    code=[("fitness/models.py", "name = models", 8, "The columns", ["`choices` allows only values from our lists.", "`avoid_for` lists sore areas that do not fit this exercise.", "`low_impact` means no jumping."]),
          ("fitness/models.py", "class Meta", 8, "Order and names", ["`ordering` sorts the exercises from A to Z.", "`limit_names` gives readable names for the page."])],
    run=RUN[:2] + ["python manage.py shell"],
    build=["Write the class in `fitness/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and type `Exercise.objects.create(name=\"Wall Push-up\")`.", "Type `Exercise.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying fitness.0001_initial... OK`", "The shell shows `<QuerySet [<Exercise: Wall Push-up>]>`", "The website itself looks the same today"],
    mistakes=[("`no such table: fitness_exercise`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `fitness` is in `INSTALLED_APPS` and the file is saved."),
              ("All rows share one list", "Write `default=list` without brackets, not `default=[]`.")],
    task=["Create an Exercise model with name, muscle, level and equipment.", "Add minutes, low impact and a list of sore areas to avoid.", "Make and apply the migrations.", "Add three exercises using the Django shell."],
    done=["The migration file exists", "Exercise.objects.count() returns 3"],
    extra="In the shell, find all low-impact exercises using filter(low_impact=True).",
    quiz=[("What does one model class become?", "One database table."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database."),
          ("What is avoid_for used for?", "To leave out exercises that do not fit a sore knee, back, shoulder or wrist.")])
