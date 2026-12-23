from kit import ADMIN
from text import k

def code(o):
    o = k.ops(o)
    o.write("services_app/admin.py", '''
from django.contrib import admin

from .models import Area, Provider


@admin.register(Area)
class AreaAdmin(admin.ModelAdmin):
    list_display = ["name", "city", "lat", "lng"]
    list_filter = ["city"]


@admin.register(Provider)
class ProviderAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "area", "rate", "experience"]
    list_filter = ["category", "area"]
    search_fields = ["name", "about"]
''')
    o.write("services_app/management/__init__.py", "")
    o.write("services_app/management/commands/__init__.py", "")
    o.write("services_app/management/commands/seed_demo.py", '''
"""Adds sample areas and providers. All names and numbers are made up. Safe to run many times."""
from django.core.management.base import BaseCommand

from services_app.models import Area, Provider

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

# category -> name, area, price per hour, years of experience, about
PROVIDERS = {
    "tutor": [
        ("Easy Maths Classes", "Navrangpura", 300, 6, "Maths and science for class 8 to 12, at home or online."),
        ("Python with Neha", "Satellite", 500, 4, "Python basics and project help for college students."),
        ("Little Stars Tuition", "Maninagar", 250, 9, "All subjects for class 1 to 7."),
        ("Clear English Coaching", "Chandkheda", 350, 5, "Spoken English and interview practice."),
    ],
    "electrician": [
        ("Bright Spark Electric", "Navrangpura", 250, 12, "Fans, lights, switches and full house wiring."),
        ("Safe Wire Services", "Vastrapur", 300, 8, "Fuse problems, new points and safety checks."),
        ("Volt Care", "Maninagar", 200, 3, "Small electric repairs on the same day."),
        ("City Power Works", "Naroda", 350, 15, "Shop and office wiring, inverters and meters."),
    ],
    "plumber": [
        ("Quick Tap Repairs", "Satellite", 250, 7, "Leaking taps, blocked sinks and new fittings."),
        ("Blue Pipe Plumbing", "Navrangpura", 300, 11, "Bathroom fitting, water tanks and pipelines."),
        ("Home Flow Plumber", "Naroda", 220, 4, "Fast help for small leaks."),
        ("Clean Drain Team", "Bopal", 400, 10, "Drain cleaning with machines."),
    ],
    "designer": [
        ("Pixel Mango Studio", "Vastrapur", 600, 5, "Logos, posters and social media designs."),
        ("Neat Card Design", "Satellite", 400, 3, "Visiting cards, invitations and banners."),
        ("Home Look Interiors", "Bopal", 800, 9, "Simple interior ideas for small homes."),
        ("Print and Paint", "Maninagar", 350, 6, "Shop boards and T-shirt prints."),
    ],
    "mobile": [
        ("Screen Fix Point", "Navrangpura", 300, 6, "Screens, batteries and charging ports."),
        ("Phone Doctor Desk", "Maninagar", 250, 5, "Water damage and speaker problems."),
        ("Smart Mobile Care", "Chandkheda", 280, 4, "Software problems and data backup."),
        ("Sector Phone Repairs", "Sector 21", 320, 8, "All common phone repairs."),
    ],
    "computer": [
        ("Fast Byte Repairs", "Vastrapur", 400, 10, "Slow laptops, SSD upgrades and virus removal."),
        ("Laptop Help Hub", "Navrangpura", 450, 7, "Keyboard, screen and battery changes."),
        ("Desk PC Service", "Naroda", 300, 12, "Desktop repair and printer setup."),
        ("Net and PC Friend", "Sector 21", 350, 5, "Wi-Fi setup and Windows installation."),
    ],
}


class Command(BaseCommand):
    help = "Add sample areas and providers"

    def handle(self, *args, **options):
        for name, city, lat, lng in AREAS:
            Area.objects.get_or_create(name=name, city=city, defaults={"lat": lat, "lng": lng})
        number = 0
        for category, rows in PROVIDERS.items():
            for name, area, rate, years, about in rows:
                number += 1
                Provider.objects.get_or_create(name=name, category=category, defaults={
                    "area": Area.objects.get(name=area), "rate": rate, "experience": years,
                    "about": about, "phone": f"00000{number:05d}",
                })
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Provider.objects.count()} providers in {Area.objects.count()} areas"
        ))
''')

LESSON = k.t(dict(
    title="Admin panel and sample data",
    goal="Manage areas and providers in the admin panel, and add 24 made-up providers with one command.",
    outcomes=["Create an admin user", "Register models in the admin", "Write a custom management command"],
    analogy="The admin panel is the staff room of your website. Visitors never see it, but staff can add, change and remove data there.",
    concepts=[("Admin site", "A ready website from Django for managing your tables."),
              ("Superuser", "A user who can do everything in the admin."),
              ("Management command", "Your own `python manage.py something` command.")],
    code=[("services_app/admin.py", "@admin.register(Provider)", 5, "Show providers in the admin", ["`list_display` chooses the columns.", "`list_filter` adds filters on the right.", "`search_fields` adds a search box."]),
          ("services_app/management/commands/seed_demo.py", "for category, rows", 7, "Add the sample providers", ["The outer loop goes over the categories.", "`get_or_create` avoids duplicate rows.", "`{number:05d}` makes 5 digits, so the phone numbers are clearly fake."])],
    run=ADMIN, open="http://127.0.0.1:8000/admin/",
    build=["Register both models in `services_app/admin.py`.", "Create the folders `services_app/management/commands/`, each with an empty `__init__.py`.", "Write `seed_demo.py`.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 24 providers in 8 areas`", "Providers can be filtered by category in the admin", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("Models are missing in the admin", "Register them in `admin.py` and restart the server.")],
    task=["Register Area and Provider in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds sample providers.", "Add one more provider from the admin panel."],
    done=["You can filter providers by category in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Add 3 areas and 5 providers for your own city.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("Why are the phone numbers fake?", "So nobody calls a real person by mistake.")]))
