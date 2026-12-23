from kit import ADMIN
from text import k

def code(o):
    o = k.ops(o)
    o.write("travel/admin.py", '''
from django.contrib import admin

from .models import Place


@admin.register(Place)
class PlaceAdmin(admin.ModelAdmin):
    list_display = ["name", "city", "interest", "ticket", "visit_minutes"]
    list_filter = ["city", "interest"]
    search_fields = ["name", "city"]
''')
    o.write("travel/management/__init__.py", "")
    o.write("travel/management/commands/__init__.py", "")
    o.write("travel/management/commands/seed_demo.py", '''
"""Adds sample places. Safe to run many times.

Positions, prices and timings are approximate and only for learning.
"""
from datetime import time

from django.core.management.base import BaseCommand

from travel.models import Place

# name, interest, latitude, longitude, ticket, minutes, opens, closes, about
PLACES = {
    "Ahmedabad": [
        ("Sabarmati Ashram", "history", 23.0607, 72.5809, 0, 90, 9, 18, "Mahatma Gandhi's home by the river, now a quiet museum."),
        ("Adalaj Stepwell", "history", 23.1667, 72.5801, 25, 60, 8, 18, "A deep stepwell with five floors of stone carving."),
        ("Kankaria Lake", "nature", 23.0063, 72.6010, 25, 90, 9, 22, "A round lake with a walking path, boats and gardens."),
        ("Sidi Saiyyed Mosque", "faith", 23.0270, 72.5810, 0, 30, 7, 18, "Famous for its stone window shaped like a tree."),
        ("Jama Masjid", "faith", 23.0240, 72.5873, 0, 45, 7, 18, "A large old mosque in the middle of the walled city."),
        ("Riverfront Park", "nature", 23.0360, 72.5740, 20, 60, 9, 21, "Flowers and a long path beside the Sabarmati river."),
        ("Law Garden Market", "shopping", 23.0270, 72.5600, 0, 60, 17, 22, "Evening market for colourful Gujarati clothes."),
        ("Manek Chowk", "food", 23.0235, 72.5890, 0, 60, 19, 23, "A night food street in the old city."),
    ],
    "Jaipur": [
        ("Hawa Mahal", "history", 26.9239, 75.8267, 50, 60, 9, 17, "The palace of winds with hundreds of small windows."),
        ("City Palace", "museum", 26.9258, 75.8237, 200, 90, 10, 17, "Royal rooms, clothes and weapons in one museum."),
        ("Jantar Mantar", "history", 26.9248, 75.8246, 50, 60, 9, 17, "Giant stone tools that measure time and stars."),
        ("Amber Fort", "history", 26.9855, 75.8513, 100, 120, 8, 17, "A hill fort with a hall of mirrors."),
        ("Nahargarh Fort", "nature", 26.9373, 75.8155, 50, 75, 10, 21, "The best place to see the whole city at sunset."),
        ("Jal Mahal View", "nature", 26.9535, 75.8462, 0, 30, 6, 21, "A palace standing in the middle of a lake."),
        ("Albert Hall Museum", "museum", 26.9117, 75.8195, 40, 75, 9, 20, "The oldest museum of Rajasthan."),
        ("Johari Bazaar", "shopping", 26.9190, 75.8260, 0, 60, 11, 21, "Jewellery, cloth and street snacks."),
    ],
    "Mumbai": [
        ("Gateway of India", "history", 18.9220, 72.8347, 0, 45, 6, 22, "The famous stone arch beside the sea."),
        ("City Art Museum", "museum", 18.9269, 72.8326, 150, 90, 10, 18, "Paintings, old statues and natural history."),
        ("CST Railway Building", "history", 18.9398, 72.8355, 0, 30, 6, 22, "A world heritage railway station with a grand front."),
        ("Marine Drive", "nature", 18.9430, 72.8238, 0, 60, 6, 23, "A long curved road for walking beside the sea."),
        ("Crawford Market", "shopping", 18.9474, 72.8346, 0, 60, 11, 20, "Fruits, spices and household shops in an old building."),
        ("Girgaon Chowpatty", "food", 18.9542, 72.8145, 0, 60, 10, 23, "Beach snacks such as bhel puri and kulfi."),
        ("Haji Ali Dargah", "faith", 18.9827, 72.8089, 0, 60, 6, 22, "A shrine at the end of a path in the sea."),
        ("Bandra Bandstand", "nature", 19.0440, 72.8190, 0, 60, 6, 22, "Rocks, sea wind and a view of the sea bridge."),
    ],
}


class Command(BaseCommand):
    help = "Add sample places"

    def handle(self, *args, **options):
        for city, rows in PLACES.items():
            for name, interest, lat, lng, ticket, minutes, opens, closes, about in rows:
                Place.objects.get_or_create(name=name, city=city, defaults={
                    "interest": interest, "lat": lat, "lng": lng, "ticket": ticket,
                    "visit_minutes": minutes, "opens": time(opens), "closes": time(closes),
                    "about": about,
                })
        cities = Place.objects.values("city").distinct().count()
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Place.objects.count()} places in {cities} cities"
        ))
''')

LESSON = k.t(dict(
    title="Admin panel and sample data",
    goal="Manage the places in Django's admin panel and add 24 sample places with one command.",
    outcomes=["Create an admin user", "Register a model in the admin", "Write a custom management command"],
    analogy="The admin panel is the staff room of your website. Visitors never see it, but staff can add, change and remove data there.",
    concepts=[("Admin site", "A ready website from Django for managing your tables."),
              ("Superuser", "A user who can do everything in the admin."),
              ("Management command", "Your own `python manage.py something` command.")],
    code=[("travel/admin.py", "@admin.register(Place)", 5, "Show places in the admin", ["`list_display` chooses the columns.", "`list_filter` adds filters on the right.", "`search_fields` adds a search box."]),
          ("travel/management/commands/seed_demo.py", "def handle", 8, "Add the sample data", ["`handle` runs when you call the command.", "`get_or_create` avoids duplicate rows.", "`time(9)` means 09:00."])],
    run=ADMIN, open="http://127.0.0.1:8000/admin/",
    build=["Register `Place` in `travel/admin.py`.", "Create the folders `travel/management/commands/`, each with an empty `__init__.py`.", "Write `seed_demo.py`.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 24 places in 3 cities`", "Places are listed in the admin with filters for city and interest", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("Places are missing in the admin", "Register the model in `admin.py` and restart the server.")],
    task=["Register Place in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds sample places.", "Add one more place from the admin panel."],
    done=["You can filter places by city in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Add 5 places of your own city to the sample data.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("What does list_filter do?", "It adds filter links on the right side of the admin list.")]))
