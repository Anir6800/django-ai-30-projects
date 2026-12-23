from kit import SHELL
from text import k

def code(o):
    o = k.ops(o)
    o.write("donors/models.py", '''
from django.db import models


class BloodGroup(models.TextChoices):
    O_NEG = "O-", "O-"
    O_POS = "O+", "O+"
    A_NEG = "A-", "A-"
    A_POS = "A+", "A+"
    B_NEG = "B-", "B-"
    B_POS = "B+", "B+"
    AB_NEG = "AB-", "AB-"
    AB_POS = "AB+", "AB+"


class Area(models.Model):
    """A part of a city. We save only its centre, never a home address."""
    name = models.CharField(max_length=60)
    city = models.CharField(max_length=60)
    lat = models.FloatField("latitude")
    lng = models.FloatField("longitude")

    class Meta:
        ordering = ["city", "name"]

    def __str__(self):
        return f"{self.name}, {self.city}"


class Donor(models.Model):
    GAPS = [(90, "90 days (men)"), (120, "120 days (women)")]

    name = models.CharField(max_length=80)
    blood_group = models.CharField(max_length=3, choices=BloodGroup.choices)
    area = models.ForeignKey(Area, on_delete=models.PROTECT, related_name="donors")
    phone = models.CharField(max_length=10, help_text="Hidden until you accept a request")
    last_donation = models.DateField(null=True, blank=True, help_text="Leave empty if never")
    gap_days = models.PositiveSmallIntegerField(
        "minimum gap between donations", choices=GAPS, default=90)
    available = models.BooleanField("I can donate now", default=True)
    consent = models.BooleanField(
        "Show my first name, blood group and area to other users", default=False)

    class Meta:
        ordering = ["blood_group", "name"]

    def __str__(self):
        return f"{self.short_name} ({self.blood_group})"

    @property
    def short_name(self):
        """Asha Patel becomes Asha P., so the full name stays private."""
        first, *rest = self.name.split()
        return f"{first} {rest[-1][0]}." if rest else first
''')
    o.run("manage.py", "makemigrations", "donors")

LESSON = k.t(dict(
    title="Models and migrations",
    goal="Create database tables for areas and donors, and think about privacy from the first day.",
    outcomes=["Write Django models", "Connect two tables with a ForeignKey", "Create and apply migrations"],
    analogy="A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved donor is one new row.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("ForeignKey", "A link to another table. Many donors can live in one area."),
              ("Data privacy", "Save only what you need. We save the area, never the home address.")],
    code=[("donors/models.py", "class Area", 6, "The Area table", ["Each area has one centre point.", "All distances will use this point."]),
          ("donors/models.py", "name = models.CharField(max_length=80)", 8, "The Donor table", ["`PROTECT` stops us from deleting an area that has donors.", "`null=True` means the date may be empty."]),
          ("donors/models.py", "def short_name", 4, "Hide the full name", ["`*rest` collects all words after the first.", "Other users see only `Asha P.`"])],
    run=SHELL,
    build=["Write the three classes in `donors/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and type `Area.objects.create(name=\"Navrangpura\", city=\"Ahmedabad\", lat=23.0365, lng=72.5611)`.", "Type `Area.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying donors.0001_initial... OK`", "The shell shows `<QuerySet [<Area: Navrangpura, Ahmedabad>]>`", "The website itself looks the same today"],
    mistakes=[("`no such table: donors_area`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `donors` is in `INSTALLED_APPS` and the file is saved."),
              ("`Cannot assign \"Navrangpura\"`", "`area` needs an Area object, not a text.")],
    task=["Create an Area model with name, city, latitude and longitude.", "Create a Donor model with blood group, area, phone and last donation date.", "Make and apply the migrations.", "Add three areas using the Django shell."],
    done=["The migration file exists", "Area.objects.count() returns 3"],
    extra="In the shell, print the short name of a donor called Ravi Kumar Shah.",
    quiz=[("What does one model class become?", "One database table."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database."),
          ("Why do we save the area and not the address?", "The app needs only an approximate distance, and an address is private.")]))
