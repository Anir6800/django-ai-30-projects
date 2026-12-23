from common import lesson

def code(o):
    o.write("plantid/models.py", '''
from django.db import models


class PlantType(models.Model):
    name = models.CharField(max_length=40, unique=True, help_text="Example: Herb")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


SHAPES = [
    ("oval", "Oval, like an egg"), ("heart", "Heart"), ("long", "Long and narrow"),
    ("feather", "Many small leaves on one stem"), ("hand", "Like an open hand"),
]
EDGES = [("smooth", "Smooth"), ("toothed", "Small teeth"), ("spiny", "Sharp spines")]
SIZES = [("small", "Up to 6 cm"), ("medium", "6 to 15 cm"), ("large", "More than 15 cm")]
SMELLS = [("yes", "Pleasant smell"), ("no", "No special smell")]
COLOURS = [("dark", "Dark green"), ("light", "Light green"), ("other", "Another colour")]


class Plant(models.Model):
    name = models.CharField(max_length=80)
    local_name = models.CharField(max_length=80, blank=True, help_text="Example: Gudhal")
    plant_type = models.ForeignKey(PlantType, on_delete=models.PROTECT, related_name="plants")
    leaf_shape = models.CharField(max_length=10, choices=SHAPES)
    leaf_edge = models.CharField(max_length=10, choices=EDGES)
    leaf_size = models.CharField(max_length=10, choices=SIZES, help_text="Length of one leaf")
    leaf_smell = models.CharField(max_length=5, choices=SMELLS, help_text="When you rub it")
    leaf_colour = models.CharField(max_length=10, choices=COLOURS)
    care = models.TextField(help_text="Light, water and other tips")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.local_name})" if self.local_name else self.name
''')
    o.run("manage.py", "makemigrations", "plantid")

LESSON = lesson(
    title="Models and migrations",
    goal="Create database tables for plants and plant types using Python classes.",
    outcomes=["Write a Django model", "Link two tables with a ForeignKey", "Create and apply migrations"],
    analogy="Think of an identity card for each plant. Every card has the same boxes: name, leaf shape, edge, size and smell. The model is the empty card, and each row is a filled card.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("ForeignKey", "A link between tables. One plant type, such as Tree, can have many plants."),
              ("Choices", "A fixed list of allowed values, so everyone uses the same words.")],
    code=[("plantid/models.py", "SHAPES = [", 8, "Fixed lists of values", ["The first word is saved, the second text is shown.", "On Day 13 we compare these words with the user's answers."]),
          ("plantid/models.py", "    plant_type = ", 6, "The card of one plant", ["`plant_type` links each plant to one type.", "`PROTECT` stops you from deleting a type that is still in use."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py shell"],
    build=["Write both classes in `plantid/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and type `PlantType.objects.create(name=\"Herb\")`.", "Type `PlantType.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying plantid.0001_initial... OK`", "The shell shows `<QuerySet [<PlantType: Herb>]>`", "The website itself looks the same today"],
    mistakes=[("`no such table: plantid_planttype`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `plantid` is in `INSTALLED_APPS` and the file is saved."),
              ("`UNIQUE constraint failed`", "A plant type with that name already exists.")],
    task=["Create a PlantType model with a name.", "Create a Plant model with leaf shape, edge, size, smell, colour and care.", "Make and apply the migrations.", "Add three plant types using the Django shell."],
    done=["The migration file exists", "PlantType.objects.count() returns 3"],
    extra="Go outside, look at one leaf and write its shape, edge and size on paper.",
    quiz=[("What does one model class become?", "One database table."),
          ("Why do we use choices for the leaf shape?", "So the same shape always has the same word, and Python can compare it."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database.")])
