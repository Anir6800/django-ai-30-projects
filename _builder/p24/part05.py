from kit import SHELL
from text import k

def code(o):
    o = k.ops(o)
    o.write("pets/models.py", '''
from django.db import models
from django.utils import timezone


class Species(models.TextChoices):
    DOG = "dog", "Dog"
    CAT = "cat", "Cat"
    BIRD = "bird", "Bird"
    RABBIT = "rabbit", "Rabbit"
    FISH = "fish", "Fish"


class Pet(models.Model):
    name = models.CharField(max_length=40)
    species = models.CharField("kind of pet", max_length=10, choices=Species.choices)
    breed = models.CharField(max_length=60, blank=True, help_text="This is optional")
    birth_date = models.DateField(help_text="A guess is fine")
    weight = models.DecimalField("weight (kg)", max_digits=5, decimal_places=2)
    notes = models.TextField(blank=True, help_text="Food, habits, things to remember")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def age(self):
        """For example: 5 months, 1 year, 7 years."""
        today = timezone.localdate()
        born = self.birth_date
        months = (today.year - born.year) * 12 + today.month - born.month
        if today.day < born.day:
            months -= 1  # this month is not complete yet
        number, word = (months // 12, "year") if months >= 12 else (months, "month")
        return f"{number} {word}" if number == 1 else f"{number} {word}s"
''')
    o.run("manage.py", "makemigrations", "pets")

LESSON = k.t(dict(
    title="Models and migrations",
    goal="Create a database table for pets using a Python class, and calculate the age of each pet.",
    outcomes=["Write a Django model", "Calculate a value with a property", "Create and apply migrations"],
    analogy="A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved pet is one new row.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("Property", "A value that is calculated when we need it and not saved."),
              ("TextChoices", "A fixed list of allowed values, such as Dog and Cat.")],
    code=[("pets/models.py", "class Species", 6, "A fixed list of pets", ["The first word is saved in the database.", "The second text is shown to people."]),
          ("pets/models.py", "class Pet", 7, "The Pet table", ["`blank=True` means the form may leave it empty.", "`DecimalField` keeps numbers like 4.20 exact."]),
          ("pets/models.py", "    def age", 9, "Calculate the age", ["First we count the complete months.", "12 months or more are shown as years."])],
    run=SHELL,
    build=["Write the `Species` and `Pet` classes in `pets/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and type `Pet.objects.create(name=\"Bruno\", species=\"dog\", breed=\"Labrador\", birth_date=\"2024-03-15\", weight=24.5)`.", "Type `Pet.objects.first().age` to see the age."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying pets.0001_initial... OK`", "The shell shows `<QuerySet [<Pet: Bruno>]>`", "The website itself looks the same today"],
    mistakes=[("`no such table: pets_pet`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `pets` is in `INSTALLED_APPS` and the file is saved."),
              ("`'str' object has no attribute 'year'`", "Read the pet from the database first. Then the date is a real date, not text.")],
    task=["Create a list of pet kinds with TextChoices.", "Create a Pet model with name, birthday and weight.", "Make and apply the migrations.", "Add three pets using the Django shell."],
    done=["The migration file exists", "Pet.objects.count() returns 3"],
    extra="Add one more kind of pet, for example Turtle.",
    quiz=[("What does one model class become?", "One database table."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database."),
          ("Why do we save the birthday and not the age?", "The age changes every month. The birthday never changes.")]))
