from kit import ADMIN
from text import k

def code(o):
    o = k.ops(o)
    o.write("donors/admin.py", '''
from django.contrib import admin

from .models import Area, Donor


@admin.register(Area)
class AreaAdmin(admin.ModelAdmin):
    list_display = ["name", "city", "lat", "lng"]
    list_filter = ["city"]


@admin.register(Donor)
class DonorAdmin(admin.ModelAdmin):
    list_display = ["short_name", "blood_group", "area", "last_donation", "available"]
    list_filter = ["blood_group", "available", "area"]
    search_fields = ["name"]
''')
    o.write("donors/management/__init__.py", "")
    o.write("donors/management/commands/__init__.py", "")
    o.write("donors/management/commands/seed_demo.py", '''
"""Adds sample areas and donors. All people and phone numbers are made up. Safe to run many times."""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from donors.models import Area, Donor

# The centre of each area (approximate).
AREAS = [
    ("Navrangpura", "Ahmedabad", 23.0365, 72.5611),
    ("Maninagar", "Ahmedabad", 22.9962, 72.5996),
    ("Satellite", "Ahmedabad", 23.0300, 72.5176),
    ("Bopal", "Ahmedabad", 23.0336, 72.4634),
    ("Vastrapur", "Ahmedabad", 23.0395, 72.5290),
    ("Naroda", "Ahmedabad", 23.0707, 72.6500),
    ("Chandkheda", "Ahmedabad", 23.1124, 72.5850),
    ("Sector 21", "Gandhinagar", 23.2330, 72.6500),
]

# name, blood group, area, days since the last donation (None = never), gap in days
DONORS = [
    ("Aarav Sample", "O+", "Navrangpura", 200, 90),
    ("Diya Sample", "O+", "Maninagar", None, 120),
    ("Kabir Demo", "O+", "Naroda", 30, 90),
    ("Meera Demo", "O+", "Bopal", 150, 120),
    ("Rohan Test", "O+", "Chandkheda", 95, 90),
    ("Sara Test", "O+", "Sector 21", None, 120),
    ("Vivaan Sample", "A+", "Satellite", 120, 90),
    ("Isha Sample", "A+", "Navrangpura", 60, 120),
    ("Arjun Demo", "A+", "Naroda", None, 90),
    ("Nisha Demo", "A+", "Vastrapur", 180, 120),
    ("Yash Test", "B+", "Maninagar", 300, 90),
    ("Pooja Test", "B+", "Navrangpura", None, 120),
    ("Dev Sample", "B+", "Satellite", 45, 90),
    ("Anaya Sample", "B+", "Chandkheda", 130, 120),
    ("Karan Demo", "B+", "Naroda", 100, 90),
    ("Riya Demo", "AB+", "Vastrapur", 210, 120),
    ("Neel Test", "AB+", "Maninagar", None, 90),
    ("Tara Test", "O-", "Navrangpura", 140, 120),
    ("Om Sample", "O-", "Bopal", 20, 90),
    ("Kiara Sample", "A-", "Maninagar", None, 120),
    ("Aditya Demo", "A-", "Sector 21", 400, 90),
    ("Zoya Demo", "B-", "Satellite", 125, 120),
    ("Manav Test", "B-", "Naroda", 91, 90),
    ("Leela Test", "AB-", "Vastrapur", None, 120),
]


class Command(BaseCommand):
    help = "Add sample areas and donors"

    def handle(self, *args, **options):
        for name, city, lat, lng in AREAS:
            Area.objects.get_or_create(name=name, city=city, defaults={"lat": lat, "lng": lng})
        today = timezone.localdate()
        for number, (name, group, area, days, gap) in enumerate(DONORS, start=1):
            last = today - timedelta(days=days) if days else None
            Donor.objects.get_or_create(name=name, phone=f"00000{number:05d}", defaults={
                "blood_group": group, "area": Area.objects.get(name=area),
                "last_donation": last, "gap_days": gap, "consent": True,
            })
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Donor.objects.count()} donors in {Area.objects.count()} areas"
        ))
''')

LESSON = k.t(dict(
    title="Admin panel and sample data",
    goal="Manage areas and donors in the admin panel, and add 24 made-up donors with one command.",
    outcomes=["Create an admin user", "Register models in the admin", "Write a custom management command"],
    analogy="The admin panel is the staff room of your website. Visitors never see it, but staff can add, change and remove data there.",
    concepts=[("Admin site", "A ready website from Django for managing your tables."),
              ("Superuser", "A user who can do everything in the admin."),
              ("Management command", "Your own `python manage.py something` command.")],
    code=[("donors/admin.py", "@admin.register(Donor)", 5, "Show donors in the admin", ["`list_display` chooses the columns.", "`list_filter` adds filters on the right.", "The phone number is not a column, because it is private."]),
          ("donors/management/commands/seed_demo.py", "today = timezone", 7, "Add the sample donors", ["Dates are counted back from today, so they never look old.", "`get_or_create` avoids duplicate rows.", "`{number:05d}` makes 5 digits, such as 00001."])],
    run=ADMIN, open="http://127.0.0.1:8000/admin/",
    build=["Register both models in `donors/admin.py`.", "Create the folders `donors/management/commands/`, each with an empty `__init__.py`.", "Write `seed_demo.py`.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 24 donors in 8 areas`", "Donors can be filtered by blood group in the admin", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("Real phone numbers in sample data", "Never do this. Use clearly fake numbers such as 00000 00001.")],
    task=["Register Area and Donor in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds sample donors.", "Add one more area from the admin panel."],
    done=["You can filter donors by blood group in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Add 3 areas of your own city to the sample data.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("Why do we count dates from today?", "So the sample data is always up to date.")]))
