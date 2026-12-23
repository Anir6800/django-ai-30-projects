from kit import ADMIN
from text import k

def code(o):
    o = k.ops(o)
    o.write("parking/admin.py", '''
from django.contrib import admin

from .models import ParkingArea, Slot


@admin.register(ParkingArea)
class ParkingAreaAdmin(admin.ModelAdmin):
    list_display = ["name", "address", "price_per_hour", "car_slots", "bike_slots"]
    search_fields = ["name", "address"]


@admin.register(Slot)
class SlotAdmin(admin.ModelAdmin):
    list_display = ["name", "area", "vehicle"]
    list_filter = ["vehicle", "area"]
''')
    o.write("parking/management/__init__.py", "")
    o.write("parking/management/commands/__init__.py", "")
    o.write("parking/management/commands/seed_demo.py", '''
"""Adds sample parking areas. The names and prices are made up. Safe to run many times."""
from django.core.management.base import BaseCommand

from parking.models import ParkingArea, Slot

# name, address, latitude, longitude, price per hour, car slots, bike slots
AREAS = [
    ("City Mall Parking", "Navrangpura", 23.0365, 72.5611, 30, 6, 6),
    ("Riverside Parking", "Ellis Bridge", 23.0180, 72.5700, 20, 8, 8),
    ("Old Market Parking", "Kalupur", 23.0290, 72.5985, 25, 4, 10),
    ("Station Parking", "Railway Station East", 23.0225, 72.6090, 20, 10, 10),
    ("University Gate Parking", "University Area", 23.0390, 72.5450, 10, 6, 12),
    ("Lake Garden Parking", "Vastrapur", 23.0395, 72.5290, 15, 6, 6),
    ("Tech Park Parking", "SG Highway", 23.0300, 72.5080, 25, 8, 4),
    ("South Bus Stand Parking", "Maninagar", 22.9962, 72.5996, 10, 6, 10),
]


class Command(BaseCommand):
    help = "Add sample parking areas"

    def handle(self, *args, **options):
        for name, address, lat, lng, price, cars, bikes in AREAS:
            area, _ = ParkingArea.objects.get_or_create(name=name, address=address, defaults={
                "lat": lat, "lng": lng, "price_per_hour": price,
                "car_slots": cars, "bike_slots": bikes,
            })
            area.make_slots()
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {ParkingArea.objects.count()} parking areas with {Slot.objects.count()} slots"
        ))
''')

LESSON = k.t(dict(
    title="Admin panel and sample data",
    goal="Manage parking areas in the admin panel, and add 8 made-up areas with 120 slots using one command.",
    outcomes=["Create an admin user", "Register models in the admin", "Write a custom management command"],
    analogy="The admin panel is the staff room of your website. Visitors never see it, but staff can add, change and remove data there.",
    concepts=[("Admin site", "A ready website from Django for managing your tables."),
              ("Superuser", "A user who can do everything in the admin."),
              ("Management command", "Your own `python manage.py something` command.")],
    code=[("parking/admin.py", "@admin.register(Slot)", 4, "Show slots in the admin", ["`list_display` chooses the columns.", "`list_filter` adds filters on the right."]),
          ("parking/management/commands/seed_demo.py", "for name, address", 6, "Add the sample areas", ["The loop reads one line of the `AREAS` list each time.", "`get_or_create` avoids duplicate rows.", "`make_slots` adds the car and bike slots."])],
    run=ADMIN, open="http://127.0.0.1:8000/admin/",
    build=["Register both models in `parking/admin.py`.", "Create the folders `parking/management/commands/`, each with an empty `__init__.py`.", "Write `seed_demo.py`.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 8 parking areas with 120 slots`", "Slots can be filtered by vehicle in the admin", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("Models are missing in the admin", "Register them in `admin.py` and restart the server.")],
    task=["Register ParkingArea and Slot in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds sample areas.", "Add one more parking area from the admin panel."],
    done=["You can filter slots by vehicle in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Add 3 parking areas for your own city.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("Why do we use made-up parking areas?", "A real place could have other prices, and people may trust our wrong data.")]))
