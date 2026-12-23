from kit import ADMIN
from text import k

def code(o):
    o = k.ops(o)
    o.write("pets/admin.py", '''
from django.contrib import admin

from .models import Pet


@admin.register(Pet)
class PetAdmin(admin.ModelAdmin):
    list_display = ["name", "species", "breed", "age", "weight"]
    list_filter = ["species"]
    search_fields = ["name", "breed"]
''')
    o.write("pets/management/__init__.py", "")
    o.write("pets/management/commands/__init__.py", "")
    o.write("pets/management/commands/seed_demo.py", '''
"""Adds made-up sample pets. Safe to run many times."""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from pets.models import Pet

# name, species, breed, age in days, weight, notes
PETS = [
    ("Bruno", "dog", "Labrador", 1150, "27.50", "Loves long walks. Eats two times a day."),
    ("Kitty", "cat", "Indian cat", 760, "3.80", "Sleeps on the balcony. Afraid of loud sounds."),
    ("Mithu", "bird", "Budgerigar", 500, "0.04", "Likes sunflower seeds, but only a few."),
    ("Snowy", "rabbit", "White rabbit", 300, "1.90", "Eats fresh hay all day."),
    ("Goldie", "fish", "Goldfish", 200, "0.03", "Lives in a 60 litre tank."),
    ("Simba", "dog", "Indian dog", 140, "8.20", "A young dog. Vaccines are not complete yet."),
]


class Command(BaseCommand):
    help = "Add sample pets"

    def handle(self, *args, **options):
        today = timezone.localdate()
        for name, species, breed, days, weight, notes in PETS:
            Pet.objects.get_or_create(name=name, species=species, defaults={
                "breed": breed, "birth_date": today - timedelta(days=days),
                "weight": weight, "notes": notes,
            })
        kinds = Pet.objects.order_by().values("species").distinct().count()
        self.stdout.write(self.style.SUCCESS(f"Ready: {Pet.objects.count()} pets of {kinds} kinds"))
''')

LESSON = k.t(dict(
    title="Admin panel and sample data",
    goal="Manage pets in the admin panel, and add 6 made-up pets with one command.",
    outcomes=["Create an admin user", "Register a model in the admin", "Write a custom management command"],
    analogy="The admin panel is the staff room of your website. Visitors never see it, but staff can add, change and remove data there.",
    concepts=[("Admin site", "A ready website from Django for managing your tables."),
              ("Superuser", "A user who can do everything in the admin."),
              ("Management command", "Your own `python manage.py something` command.")],
    code=[("pets/admin.py", "@admin.register", 5, "Show pets in the admin", ["`list_display` chooses the columns. `age` works too.", "`list_filter` adds filters on the right.", "`search_fields` adds a search box."]),
          ("pets/management/commands/seed_demo.py", "        today = ", 6, "Add the sample pets", ["The loop reads one line of the `PETS` list each time.", "`get_or_create` avoids duplicate rows.", "Birthdays are calculated from today, so the ages look right."])],
    run=ADMIN, open="http://127.0.0.1:8000/admin/",
    build=["Register `Pet` in `pets/admin.py`.", "Create the folders `pets/management/commands/`, each with an empty `__init__.py`.", "Write `seed_demo.py`.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 6 pets of 5 kinds`", "Pets can be filtered by kind in the admin", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("Pets are missing in the admin", "Register the model in `admin.py` and restart the server.")],
    task=["Register Pet in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds sample pets.", "Add one more pet from the admin panel."],
    done=["You can filter pets by kind in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Add 3 more sample pets.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("What does `today - timedelta(days=300)` mean?", "The date 300 days ago.")]))
