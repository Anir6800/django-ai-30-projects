from common import RUN, lesson

def code(o):
    o.write("lostfound/admin.py", '''
from django.contrib import admin

from .models import Item, Place


@admin.register(Place)
class PlaceAdmin(admin.ModelAdmin):
    list_display = ["name", "area"]
    list_filter = ["area"]
    search_fields = ["name"]


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ["title", "kind", "category", "colour", "place", "date"]
    list_filter = ["kind", "category"]
    search_fields = ["title", "description"]
''')
    o.write("lostfound/management/__init__.py", "")
    o.write("lostfound/management/commands/__init__.py", "")
    o.write("lostfound/management/commands/seed_demo.py", '''
"""Adds sample places and items. Safe to run many times."""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from lostfound.models import Item, Place

PLACES = {
    "Academic block": ["Library", "Computer lab", "Exam hall"],
    "Student centre": ["Canteen", "Auditorium"],
    "Outdoor area": ["Parking", "Sports ground", "Main gate"],
}

# kind, title, category, colour, place, days ago, description
ITEMS = [
    ("lost", "Black laptop bag", "bag", "black", "Computer lab", 5,
     "Black bag with two zips. It has a charger and a maths notebook inside."),
    ("lost", "Keys with a red tag", "keys", "grey", "Parking", 2,
     "Three silver keys on one ring with a small red plastic tag."),
    ("lost", "Brown leather wallet", "wallet", "brown", "Canteen", 6,
     "Old brown wallet with a button. There is a bus pass inside."),
    ("lost", "Green cricket cap", "clothing", "green", "Sports ground", 4,
     "Dark green cap with a white line on the front."),
    ("found", "Blue bottle with a star sticker", "bottle", "blue", "Canteen", 1,
     "Blue steel water bottle with a yellow star sticker. It was left on a table."),
    ("found", "Black backpack", "bag", "black", "Computer lab", 4,
     "Black bag with zips and a laptop charger inside. Found under a desk."),
    ("found", "Bunch of keys", "keys", "grey", "Main gate", 1,
     "Silver keys on a ring with a red tag. Found near the gate."),
    ("found", "Red umbrella", "other", "red", "Main gate", 3,
     "Folding red umbrella with a black handle."),
    ("found", "Grey calculator", "electronics", "grey", "Exam hall", 5,
     "Scientific calculator with a scratch on the back cover."),
    ("found", "White earphones", "electronics", "white", "Library", 2,
     "White wired earphones found in the reading room."),
]


class Command(BaseCommand):
    help = "Add sample places and items"

    def handle(self, *args, **options):
        for area, names in PLACES.items():
            for name in names:
                Place.objects.get_or_create(name=name, defaults={"area": area})
        today = timezone.localdate()
        for kind, title, category, colour, place, days, text in ITEMS:
            Item.objects.get_or_create(kind=kind, title=title, defaults={
                "category": category, "colour": colour, "description": text,
                "place": Place.objects.get(name=place), "date": today - timedelta(days=days),
            })
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Place.objects.count()} places, {Item.objects.count()} items"
        ))
''')

LESSON = lesson(
    title="Admin panel and sample data",
    goal="Manage your data in Django's admin panel and fill the database with one command.",
    outcomes=["Create an admin user", "Register models in the admin", "Write a custom management command"],
    analogy="The admin panel is the staff room of your website. Visitors never see it, but staff can add, change and remove data there.",
    concepts=[("Admin site", "A ready website from Django for managing your tables."),
              ("Superuser", "A user who can do everything in the admin."),
              ("Management command", "Your own `python manage.py something` command.")],
    code=[("lostfound/admin.py", "@admin.register(Item)", 5, "Show items in the admin", ["`list_display` chooses the columns.", "`list_filter` adds filters on the right.", "`search_fields` adds a search box."]),
          ("lostfound/management/commands/seed_demo.py", "def handle", 10, "Add the sample data", ["`handle` runs when you call the command.", "`get_or_create` avoids duplicate rows.", "Dates are counted back from today, so the samples always look recent."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py createsuperuser", "python manage.py runserver"],
    open="http://127.0.0.1:8000/admin/",
    build=["Register both models in `lostfound/admin.py`.", "Create the folders `lostfound/management/commands/`, each with an empty `__init__.py`.", "Write `seed_demo.py`.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 8 places, 10 items`", "Places and Items are listed in the admin", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("Models are missing in the admin", "Register them in `admin.py` and restart the server.")],
    task=["Register Place and Item in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds places and items.", "Add one more place from the admin panel."],
    done=["You can search items in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Replace the sample places with real places from your own campus.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("What does list_display control?", "The columns shown in the admin list.")])
