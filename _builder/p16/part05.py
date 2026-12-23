from text import K


def code(o):
    o = K.ops(o)
    o.write("outfits/models.py", '''
from django.db import models

KINDS = [
    ("top", "Top"), ("bottom", "Bottom"), ("onepiece", "One-piece"),
    ("outer", "Jacket or sweater"), ("shoes", "Shoes"), ("accessory", "Accessory"),
]
COLOURS = [
    ("black", "Black"), ("white", "White"), ("grey", "Grey"), ("brown", "Brown"),
    ("cream", "Cream"), ("blue", "Blue"), ("green", "Green"), ("red", "Red"),
    ("pink", "Pink"), ("yellow", "Yellow"),
]
OCCASIONS = [
    ("college", "College"), ("office", "Office"), ("party", "Party"),
    ("festival", "Festival"), ("sport", "Sport"), ("home", "Home"),
]
WARMTH = [(1, "1 - Very light"), (2, "2 - Light"), (3, "3 - Medium"), (4, "4 - Warm"), (5, "5 - Very warm")]


class ClothingItem(models.Model):
    name = models.CharField(max_length=80)
    kind = models.CharField("Type", max_length=10, choices=KINDS, default="top")
    colour = models.CharField(max_length=10, choices=COLOURS, default="blue")
    warmth = models.PositiveSmallIntegerField(choices=WARMTH, default=1)
    rain_safe = models.BooleanField(default=False, help_text="Rain does not harm it")
    occasions = models.CharField(
        max_length=80, blank=True, help_text="Separated by commas: college, home",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name", "id"]

    def __str__(self):
        return self.name

    def occasion_list(self):
        return [name.strip() for name in self.occasions.split(",") if name.strip()]
''')
    o.run("manage.py", "makemigrations", "outfits")


LESSON = K.lesson(
    title="Models and migrations",
    goal="Create a database table for clothes using a Python class.",
    outcomes=["Write a Django model", "Choose the right field types", "Create and apply migrations"],
    analogy="Imagine a paper label on every hanger in your cupboard: name, type, colour, how warm. The model is the empty label, and each saved item is one filled label.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("Field", "One column, such as short text, a number or yes/no."),
              ("Migration", "A saved list of database changes that Django can apply.")],
    code=[("outfits/models.py", "OCCASIONS = [", 4, "Fixed lists", ["The first word is saved, the second is shown to people.", "With fixed words the program can compare your clothes with your plan."]),
          ("outfits/models.py", "class ClothingItem", 9, "The clothes table", ["`warmth` is a number, so we can add it up later.", "`BooleanField` stores only yes or no."]),
          ("outfits/models.py", "def occasion_list", 2, "Text becomes a list", ["`college, home` becomes a list with two words.", "Every part of the app uses this one function."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py shell"],
    build=["Write the lists `KINDS`, `COLOURS`, `OCCASIONS` and `WARMTH` in `outfits/models.py`.", "Write the `ClothingItem` class.", "Run `python manage.py makemigrations`, then `python manage.py migrate`.", "Open `python manage.py shell` and type `ClothingItem.objects.create(name=\"Blue Raincoat\", rain_safe=True)`.", "Type `ClothingItem.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying outfits.0001_initial... OK`", "The shell shows `<QuerySet [<ClothingItem: Blue Raincoat>]>`", "The website itself looks the same today"],
    mistakes=[("`no such table: outfits_clothingitem`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `outfits` is in `INSTALLED_APPS` and the file is saved."),
              ("The shell shows `ClothingItem object (1)`", "Write the `__str__` method and restart the shell.")],
    task=["Create a ClothingItem model with name, type, colour, warmth, rain-safe and occasions.", "Write the fixed lists for the choices.", "Make and apply the migration.", "Add three items using the Django shell."],
    done=["The migration file exists", "ClothingItem.objects.count() returns 3"],
    extra="In the shell, find all rain-safe items using filter(rain_safe=True).",
    quiz=[("What does one model class become?", "One database table."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database."),
          ("Why is warmth a number and not a word?", "So the program can add and compare it.")])
