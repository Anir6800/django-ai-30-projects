from text import K


def code(o):
    o = K.ops(o)
    o.write("outfits/admin.py", '''
from django.contrib import admin

from .models import ClothingItem


@admin.register(ClothingItem)
class ClothingItemAdmin(admin.ModelAdmin):
    list_display = ["name", "kind", "colour", "warmth", "rain_safe"]
    list_filter = ["kind", "rain_safe"]
    search_fields = ["name"]
''')
    o.write("outfits/management/__init__.py", "")
    o.write("outfits/management/commands/__init__.py", "")
    o.write("outfits/management/commands/seed_demo.py", '''
"""Adds a sample wardrobe. Safe to run many times."""
from django.core.management.base import BaseCommand

from outfits.models import ClothingItem

# name | type | colour | warmth | rain-safe | occasions
ITEMS = """
White Cotton T-shirt | top | white | 1 | no | college, sport, home
Blue Office Shirt | top | blue | 2 | no | office, college
Cream Linen Kurta | top | cream | 1 | no | festival, college, home
Red Check Shirt | top | red | 2 | no | college, party
Black Party Top | top | black | 2 | no | party
Grey Sports Jersey | top | grey | 1 | no | sport
Grey Thermal Top | top | grey | 3 | no | college, office, home
Blue Jeans | bottom | blue | 2 | no | college, party, home
Black Office Trousers | bottom | black | 2 | no | office, party
Cream Linen Trousers | bottom | cream | 1 | no | office, college, festival, home
Black Track Pants | bottom | black | 1 | yes | sport, home
Brown Wool Trousers | bottom | brown | 3 | no | office, college
Green Silk Saree | onepiece | green | 3 | no | festival, party
Yellow Cotton Salwar Suit | onepiece | yellow | 2 | no | college, office, festival, home
Blue Raincoat | outer | blue | 1 | yes | college, office, sport
Blue Denim Jacket | outer | blue | 2 | no | college, party
Grey Wool Sweater | outer | grey | 3 | no | college, office, festival, home
Black Winter Coat | outer | black | 5 | yes | college, office, party
White Sports Shoes | shoes | white | 2 | no | sport, college
Black Leather Shoes | shoes | black | 2 | no | office, party
Brown Sandals | shoes | brown | 1 | no | festival, college, home
Black Rain Boots | shoes | black | 2 | yes | college, office, home
Black Umbrella | accessory | black | 1 | yes | college, office, party, festival, home
Red Wool Scarf | accessory | red | 4 | no | college, office, party, festival, home
White Cap | accessory | white | 1 | no | sport, college, home
"""


class Command(BaseCommand):
    help = "Add a sample wardrobe"

    def handle(self, *args, **options):
        for line in ITEMS.strip().splitlines():
            name, kind, colour, warmth, rain, occasions = [x.strip() for x in line.split("|")]
            ClothingItem.objects.get_or_create(name=name, defaults={
                "kind": kind, "colour": colour, "warmth": warmth,
                "rain_safe": rain == "yes", "occasions": occasions,
            })
        kinds = ClothingItem.objects.values("kind").order_by("kind").distinct().count()
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {ClothingItem.objects.count()} items, {kinds} types"
        ))
''')


LESSON = K.lesson(
    title="Admin panel and sample data",
    goal="Manage clothes in Django's admin panel and fill the wardrobe with one command.",
    outcomes=["Create an admin user", "Register a model in the admin", "Write a custom management command"],
    analogy="The admin panel is the store room of a clothes shop. Customers see only the shop. The staff add, change and remove clothes in the store room.",
    concepts=[("Admin site", "A ready website from Django for managing your tables."),
              ("Management command", "Your own `python manage.py something` command."),
              ("Seed data", "Sample rows, so the app is not empty on the first day.")],
    code=[("outfits/admin.py", "@admin.register(ClothingItem)", 5, "Show clothes in the admin", ["`list_display` chooses the columns.", "`list_filter` adds filters on the right.", "`search_fields` adds a search box."]),
          ("outfits/management/commands/seed_demo.py", "def handle", 7, "Add the sample data", ["One text line becomes one item.", "`get_or_create` avoids duplicate rows.", "The word yes becomes True."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py createsuperuser", "python manage.py runserver"],
    open="http://127.0.0.1:8000/admin/",
    build=["Register `ClothingItem` in `outfits/admin.py`.", "Create the folders `outfits/management/commands/`, each with an empty `__init__.py`.", "Write `seed_demo.py` with one line for each item.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 25 items, 6 types`", "Clothes are listed in the admin", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("`not enough values to unpack`", "Each line needs five `|` signs.")],
    task=["Register ClothingItem in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds sample clothes.", "Add one more item from the admin panel."],
    done=["You can search clothes in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Add five more items that people in your town often wear.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("Why do we add sample clothes?", "So we can test the app before users add their own.")])
