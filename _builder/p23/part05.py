from kit import SHELL
from text import k

def code(o):
    o = k.ops(o)
    o.write("services_app/models.py", '''
from django.db import models


class Category(models.TextChoices):
    TUTOR = "tutor", "Tutor"
    ELECTRICIAN = "electrician", "Electrician"
    PLUMBER = "plumber", "Plumber"
    DESIGNER = "designer", "Designer"
    MOBILE = "mobile", "Mobile repair"
    COMPUTER = "computer", "Computer repair"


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


class Provider(models.Model):
    name = models.CharField("name or shop name", max_length=80)
    category = models.CharField(max_length=20, choices=Category.choices)
    area = models.ForeignKey(Area, on_delete=models.PROTECT, related_name="providers")
    rate = models.PositiveIntegerField("price per hour (Rs)")
    experience = models.PositiveSmallIntegerField("years of experience", default=1)
    about = models.TextField(help_text="What work do you do?")
    phone = models.CharField(max_length=10, help_text="Hidden until you accept a booking")

    class Meta:
        ordering = ["category", "name"]

    def __str__(self):
        return self.name
''')
    o.run("manage.py", "makemigrations", "services_app")

LESSON = k.t(dict(
    title="Models and migrations",
    goal="Create database tables for areas and service providers using Python classes.",
    outcomes=["Write Django models", "Connect two tables with a ForeignKey", "Create and apply migrations"],
    analogy="A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved provider is one new row.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("ForeignKey", "A link to another table. Many providers can work in one area."),
              ("TextChoices", "A fixed list of allowed values, such as Tutor and Plumber.")],
    code=[("services_app/models.py", "class Category", 7, "A fixed list of services", ["The first word is saved in the database.", "The second text is shown to people."]),
          ("services_app/models.py", "class Area", 6, "The Area table", ["Each area has one centre point.", "All distances will use this point, not a home address."]),
          ("services_app/models.py", "class Provider", 8, "The Provider table", ["`PROTECT` stops us from deleting an area that has providers.", "`PositiveIntegerField` does not allow a negative price."])],
    run=SHELL,
    build=["Write the three classes in `services_app/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and type `Area.objects.create(name=\"Navrangpura\", city=\"Ahmedabad\", lat=23.0365, lng=72.5611)`.", "Type `Area.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying services_app.0001_initial... OK`", "The shell shows `<QuerySet [<Area: Navrangpura, Ahmedabad>]>`", "The website itself looks the same today"],
    mistakes=[("`no such table: services_app_area`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `services_app` is in `INSTALLED_APPS` and the file is saved."),
              ("`Cannot assign \"Navrangpura\"`", "`area` needs an Area object, not a text.")],
    task=["Create a list of service categories with TextChoices.", "Create an Area model and a Provider model.", "Make and apply the migrations.", "Add three areas using the Django shell."],
    done=["The migration file exists", "Area.objects.count() returns 3"],
    extra="Add two more categories, for example Carpenter and Painter.",
    quiz=[("What does one model class become?", "One database table."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database."),
          ("Why do we save the area and not the address?", "An address is private. The area is enough to show the distance.")]))
