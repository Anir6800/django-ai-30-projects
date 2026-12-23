from kit import SHELL
from text import k

def code(o):
    o = k.ops(o)
    o.write("travel/models.py", '''
from datetime import time

from django.db import models


class Interest(models.TextChoices):
    HISTORY = "history", "History"
    NATURE = "nature", "Nature and views"
    FOOD = "food", "Food"
    SHOPPING = "shopping", "Shopping"
    MUSEUM = "museum", "Art and museums"
    FAITH = "faith", "Religious places"


class Place(models.Model):
    name = models.CharField(max_length=80)
    city = models.CharField(max_length=60)
    interest = models.CharField(
        max_length=20, choices=Interest.choices, default=Interest.HISTORY)
    lat = models.FloatField("latitude", help_text="Example: 23.0225")
    lng = models.FloatField("longitude", help_text="Example: 72.5714")
    ticket = models.PositiveIntegerField("ticket price (Rs)", default=0)
    visit_minutes = models.PositiveIntegerField("visit time (minutes)", default=60)
    opens = models.TimeField(default=time(9, 0), help_text="Example: 09:00")
    closes = models.TimeField(default=time(18, 0), help_text="Example: 18:00")
    about = models.TextField(blank=True)

    class Meta:
        ordering = ["city", "name"]

    def __str__(self):
        return f"{self.name}, {self.city}"
''')
    o.run("manage.py", "makemigrations", "travel")

LESSON = k.t(dict(
    title="Models and migrations",
    goal="Create a database table for places, with their position, ticket price and opening hours.",
    outcomes=["Write a Django model", "Choose the right field types", "Create and apply migrations"],
    analogy="A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved place is one new row.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("Latitude and longitude", "Two numbers that give a position on the Earth, like a cricket pitch marked by row and column."),
              ("Migration", "A saved list of database changes that Django can apply.")],
    code=[("travel/models.py", "class Interest", 7, "A fixed list of choices", ["The first word is saved in the database.", "The second text is shown to people.", "Fixed choices stop spelling mistakes."]),
          ("travel/models.py", "class Place", 12, "The Place table", ["`FloatField` stores numbers with a decimal point.", "`ticket` and `visit_minutes` cannot be negative.", "`default` is used when no value is given."])],
    run=SHELL,
    build=["Write both classes in `travel/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and type `Place.objects.create(name=\"Law Garden\", city=\"Ahmedabad\", lat=23.027, lng=72.56)`.", "Type `Place.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying travel.0001_initial... OK`", "The shell shows `<QuerySet [<Place: Law Garden, Ahmedabad>]>`", "The website itself looks the same today"],
    mistakes=[("`no such table: travel_place`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `travel` is in `INSTALLED_APPS` and the file is saved."),
              ("`NOT NULL constraint failed: travel_place.lat`", "Give both `lat` and `lng` when you create a place.")],
    task=["Create a list of interests with TextChoices.", "Create a Place model with name, city, position, ticket, visit time and opening hours.", "Make and apply the migrations.", "Add three places of your own city using the Django shell."],
    done=["The migration file exists", "Place.objects.count() returns 3"],
    extra="In the shell, find all free places with Place.objects.filter(ticket=0).",
    quiz=[("What does one model class become?", "One database table."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database."),
          ("Why use TextChoices for interests?", "Only words from the list can be chosen, so there are no spelling mistakes.")]))
