from kit import SHELL
from text import k

def code(o):
    o = k.ops(o)
    o.write("parking/models.py", '''
from django.db import models


class Vehicle(models.TextChoices):
    CAR = "car", "Car"
    BIKE = "bike", "Bike"


class ParkingArea(models.Model):
    name = models.CharField(max_length=80)
    address = models.CharField(max_length=120, help_text="Street or part of the city")
    lat = models.FloatField("latitude")
    lng = models.FloatField("longitude")
    price_per_hour = models.PositiveIntegerField("price per hour (Rs)")
    car_slots = models.PositiveSmallIntegerField("number of car slots", default=5)
    bike_slots = models.PositiveSmallIntegerField("number of bike slots", default=5)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def make_slots(self):
        """Adds the missing slots: C1, C2 ... for cars and B1, B2 ... for bikes."""
        plan = [(Vehicle.CAR, "C", self.car_slots), (Vehicle.BIKE, "B", self.bike_slots)]
        for vehicle, letter, total in plan:
            for number in range(1, total + 1):
                name = f"{letter}{number}"
                self.slots.get_or_create(name=name, defaults={"vehicle": vehicle})


class Slot(models.Model):
    """One marked place on the ground for one vehicle."""
    area = models.ForeignKey(ParkingArea, on_delete=models.CASCADE, related_name="slots")
    name = models.CharField(max_length=5)
    vehicle = models.CharField(max_length=4, choices=Vehicle.choices)

    class Meta:
        ordering = ["area", "id"]
        constraints = [
            models.UniqueConstraint(fields=["area", "name"], name="one_slot_name_per_area"),
        ]

    def __str__(self):
        return f"{self.name}, {self.area}"
''')
    o.run("manage.py", "makemigrations", "parking")

LESSON = k.t(dict(
    title="Models and migrations",
    goal="Create database tables for parking areas and their slots using Python classes.",
    outcomes=["Write Django models", "Connect two tables with a ForeignKey", "Create and apply migrations"],
    analogy="A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved parking area is one new row.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("ForeignKey", "A link to another table. One area has many slots."),
              ("Unique constraint", "A rule in the database: one area cannot have two slots named C1.")],
    code=[("parking/models.py", "class ParkingArea", 8, "The ParkingArea table", ["Each field becomes one column.", "Latitude and longitude are the position on the map."]),
          ("parking/models.py", "def make_slots", 7, "Make the slots", ["Car slots start with C and bike slots with B.", "`get_or_create` adds only the slots that are missing."]),
          ("parking/models.py", "class Slot", 5, "The Slot table", ["Each slot belongs to one area.", "`CASCADE` removes the slots when the area is deleted."])],
    run=SHELL,
    build=["Write the three classes in `parking/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and type `area = ParkingArea.objects.create(name=\"City Mall Parking\", address=\"Navrangpura\", lat=23.0365, lng=72.5611, price_per_hour=30, car_slots=6, bike_slots=6)`.", "Type `area.make_slots()` and then `area.slots.all()`."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying parking.0001_initial... OK`", "`area.slots.count()` returns 12", "The website itself looks the same today"],
    mistakes=[("`no such table: parking_parkingarea`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `parking` is in `INSTALLED_APPS` and the file is saved."),
              ("`UNIQUE constraint failed`", "This area already has a slot with that name.")],
    task=["Create a ParkingArea model and a Slot model.", "Write make_slots to add car and bike slots.", "Make and apply the migrations.", "Add two parking areas using the Django shell."],
    done=["The migration file exists", "ParkingArea.objects.count() returns 2"],
    extra="Add a third vehicle type, for example Electric car.",
    quiz=[("What does one model class become?", "One database table."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database."),
          ("Why is Slot a separate table?", "One area has many slots, and each slot needs its own bookings.")]))
