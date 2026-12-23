from common import RUN, lesson

def code(o):
    o.write("plantcare/models.py", '''
from django.db import models


class Crop(models.Model):
    name = models.CharField(max_length=60, unique=True)
    local_name = models.CharField(max_length=60, blank=True, help_text="Example: Tamatar")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


SIGNS = [
    ("brown", "Brown spots or dry areas"),
    ("yellow", "Yellow areas"),
    ("white", "White powder"),
    ("other", "Other signs"),
]


class Disease(models.Model):
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name="diseases")
    name = models.CharField(max_length=100)
    main_sign = models.CharField(
        max_length=10, choices=SIGNS, help_text="What you see first on the leaf",
    )
    signs = models.TextField(help_text="How the leaf looks")
    care = models.TextField(help_text="Safe first steps")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["crop__name", "name"]

    def __str__(self):
        return f"{self.name} ({self.crop})"
''')
    o.run("manage.py", "makemigrations", "plantcare")

LESSON = lesson(
    title="Models and migrations",
    goal="Create database tables for crops and their diseases using Python classes.",
    outcomes=["Write a Django model", "Link two tables with a ForeignKey", "Create and apply migrations"],
    analogy="Think of a farm notebook. One page is for each crop, and under it you write the diseases of that crop. The page is the Crop table and the lines are the Disease table.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("ForeignKey", "A link between tables. One crop can have many diseases."),
              ("Migration", "A saved list of database changes that Django can apply.")],
    code=[("plantcare/models.py", "class Crop", 3, "The Crop table", ["`unique=True` stops two crops with the same name.", "`blank=True` means the local name may be empty."]),
          ("plantcare/models.py", "class Disease", 9, "The Disease table", ["`crop` links each disease to one crop.", "`main_sign` uses a fixed list. We compare it with the photo on Day 13.", "`care` holds safe first steps, not medicine doses."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py shell"],
    build=["Write both classes in `plantcare/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and type `Crop.objects.create(name=\"Tomato\", local_name=\"Tamatar\")`.", "Type `Crop.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying plantcare.0001_initial... OK`", "The shell shows `<QuerySet [<Crop: Tomato>]>`", "The website itself looks the same today"],
    mistakes=[("`no such table: plantcare_crop`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `plantcare` is in `INSTALLED_APPS` and the file is saved."),
              ("`UNIQUE constraint failed`", "A crop with that name already exists.")],
    task=["Create a Crop model with name and local name.", "Create a Disease model with crop, name, main sign, signs and care.", "Make and apply the migrations.", "Add three crops using the Django shell."],
    done=["The migration file exists", "Crop.objects.count() returns 3"],
    extra="In the shell, add one disease to a crop and read it back with crop.diseases.all().",
    quiz=[("What does one model class become?", "One database table."),
          ("What does a ForeignKey do?", "It links a row to a row in another table."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database.")])
