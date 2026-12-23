from common import RUN, lesson

def code(o):
    o.write("lostfound/models.py", '''
from django.db import models


class Place(models.Model):
    name = models.CharField(max_length=60, unique=True)
    area = models.CharField(max_length=60, help_text="Example: Academic block")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


KINDS = [("lost", "Lost"), ("found", "Found")]
CATEGORIES = [
    ("bag", "Bag"), ("bottle", "Bottle"), ("clothing", "Clothing"), ("documents", "ID card or documents"),
    ("electronics", "Electronics"), ("keys", "Keys"), ("wallet", "Wallet"), ("other", "Other"),
]
COLOURS = [
    ("black", "Black"), ("blue", "Blue"), ("brown", "Brown"), ("green", "Green"), ("grey", "Grey or silver"),
    ("pink", "Pink"), ("red", "Red"), ("white", "White"), ("yellow", "Yellow"), ("mixed", "Many colours"),
]


class Item(models.Model):
    kind = models.CharField(max_length=5, choices=KINDS)
    title = models.CharField(max_length=100, help_text="Example: Blue water bottle")
    category = models.CharField(max_length=20, choices=CATEGORIES)
    colour = models.CharField(max_length=10, choices=COLOURS, help_text="The main colour")
    place = models.ForeignKey(Place, on_delete=models.PROTECT)
    date = models.DateField(help_text="The day it was lost or found")
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.get_kind_display()}: {self.title}"
''')
    o.run("manage.py", "makemigrations", "lostfound")

LESSON = lesson(
    title="Models and migrations",
    goal="Create database tables for places and lost or found items using Python classes.",
    outcomes=["Write a Django model", "Limit a field to fixed choices", "Create and apply migrations"],
    analogy="A lost-and-found office has a register. Each page has the same columns: what, colour, place and date. A model decides those columns, and each saved item is one new row.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("Choices", "A fixed list of allowed values, so nobody writes blu or dark blue for blue."),
              ("ForeignKey", "A link to a row in another table. Each item points to one place.")],
    code=[("lostfound/models.py", "class Place", 3, "The Place table", ["`unique=True` stops two places with the same name.", "`area` joins nearby places. We use it for matching on Day 13."]),
          ("lostfound/models.py", "class Item", 9, "The Item table", ["One table holds both lost and found items. `kind` tells them apart.", "`choices` gives a dropdown and keeps the data clean.", "`PROTECT` stops us from deleting a place that is in use."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py shell"],
    build=["Write both classes in `lostfound/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and type `Place.objects.create(name=\"Library\", area=\"Academic block\")`.", "Type `Place.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying lostfound.0001_initial... OK`", "The shell shows `<QuerySet [<Place: Library>]>`", "The website itself looks the same today"],
    mistakes=[("`no such table: lostfound_place`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `lostfound` is in `INSTALLED_APPS` and the file is saved."),
              ("`UNIQUE constraint failed`", "A place with that name already exists.")],
    task=["Create a Place model with name and area.", "Create an Item model with kind, title, category, colour, place, date and description.", "Make and apply the migrations.", "Add three places using the Django shell."],
    done=["The migration file exists", "Place.objects.count() returns 3"],
    extra="In the shell, create one Item and link it to a place that you saved.",
    quiz=[("What does one model class become?", "One database table."),
          ("Why do we use choices for the colour?", "Everyone picks from the same list, so the app can compare colours."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database.")])
