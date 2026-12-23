from common import lesson

def code(o):
    o.write("plantid/admin.py", '''
from django.contrib import admin

from .models import Plant, PlantType


@admin.register(PlantType)
class PlantTypeAdmin(admin.ModelAdmin):
    list_display = ["name"]


@admin.register(Plant)
class PlantAdmin(admin.ModelAdmin):
    list_display = ["name", "local_name", "plant_type", "leaf_shape"]
    list_filter = ["plant_type", "leaf_shape"]
    search_fields = ["name", "local_name"]
''')
    o.write("plantid/management/__init__.py", "")
    o.write("plantid/management/commands/__init__.py", "")
    o.write("plantid/management/commands/seed_demo.py", '''
"""Adds plant types and common Indian plants. Safe to run many times."""
from django.core.management.base import BaseCommand

from plantid.models import Plant, PlantType

FIELDS = ["local_name", "plant_type", "leaf_shape", "leaf_edge", "leaf_size",
          "leaf_smell", "leaf_colour", "care"]
PLANTS = {
    "Holy basil": ("Tulsi", "Herb", "oval", "toothed", "small", "yes", "dark",
                   "Needs sunlight for some hours every day. Water when the top soil is dry."),
    "Mint": ("Pudina", "Herb", "oval", "toothed", "small", "yes", "light",
             "Likes moist soil and some shade. It spreads fast, so grow it in a pot."),
    "Curry leaf": ("Kadi patta", "Shrub", "feather", "smooth", "small", "yes", "dark",
                   "Likes strong sun and warm weather. Do not give too much water."),
    "Neem": ("", "Tree", "feather", "toothed", "medium", "no", "dark",
             "Needs full sun and a lot of space. An old tree needs very little water."),
    "Mango": ("Aam", "Tree", "long", "smooth", "large", "no", "dark",
              "Needs full sun and deep soil. Water a young tree often."),
    "Banana": ("Kela", "Herb", "long", "smooth", "large", "no", "light",
               "Needs a lot of water, sun and good soil. The tall trunk is not wood."),
    "Papaya": ("Papita", "Herb", "hand", "toothed", "large", "no", "light",
               "Needs full sun. Water must not stand around the roots."),
    "Hibiscus": ("Gudhal", "Shrub", "oval", "toothed", "medium", "no", "dark",
                 "Needs sunlight for flowers. Water often in summer."),
    "Rose": ("Gulab", "Shrub", "feather", "toothed", "small", "no", "dark",
             "Needs sun in the morning. Cut old flowers so that new ones grow."),
    "Aloe vera": ("Ghritkumari", "Succulent", "long", "spiny", "large", "no", "light",
                  "Keep it in bright light. Water only when the soil is fully dry."),
    "Snake plant": ("", "Succulent", "long", "smooth", "large", "no", "other",
                    "Grows in low light too. Water rarely. Harmful to pets if eaten."),
    "Money plant": ("", "Climber", "heart", "smooth", "medium", "no", "light",
                    "Grows indoors in soil or water. Harmful to children and pets if eaten."),
    "Betel leaf": ("Paan", "Climber", "heart", "smooth", "medium", "yes", "dark",
                   "Likes shade, warm air and moist soil. Give it something to climb."),
    "Peepal": ("", "Tree", "heart", "smooth", "medium", "no", "dark",
               "A very large tree. Do not plant it near walls, because roots can break them."),
    "Banyan": ("Bargad", "Tree", "oval", "smooth", "large", "no", "dark",
               "Needs a very large open place. Its hanging roots become new trunks."),
}


class Command(BaseCommand):
    help = "Add plant types and sample plants"

    def handle(self, *args, **options):
        for name, values in PLANTS.items():
            details = dict(zip(FIELDS, values))
            kind, _ = PlantType.objects.get_or_create(name=details["plant_type"])
            details["plant_type"] = kind
            Plant.objects.get_or_create(name=name, defaults=details)
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {PlantType.objects.count()} plant types, {Plant.objects.count()} plants"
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
    code=[("plantid/admin.py", "@admin.register(Plant)", 5, "Show plants in the admin", ["`list_display` chooses the columns.", "`list_filter` adds filters on the right.", "`search_fields` adds a search box."]),
          ("plantid/management/commands/seed_demo.py", "def handle", 9, "Add the sample data", ["`zip` joins the field names with the values.", "`get_or_create` avoids duplicate rows.", "The plant type comes first, because each plant needs one."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py createsuperuser", "python manage.py runserver"],
    open="http://127.0.0.1:8000/admin/",
    build=["Register both models in `plantid/admin.py`.", "Create the folders `plantid/management/commands/`, each with an empty `__init__.py`.", "Write `seed_demo.py`.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 5 plant types, 15 plants`", "Plants and Plant types are listed in the admin", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("Models are missing in the admin", "Register them in `admin.py` and restart the server.")],
    task=["Register PlantType and Plant in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds plants.", "Add one more plant from the admin panel."],
    done=["You can filter plants by leaf shape in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Add two plants from your own street. Check the facts in a plant book or with someone who knows them.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("Why must the plant type be created first?", "Each plant has a ForeignKey to a plant type.")])
