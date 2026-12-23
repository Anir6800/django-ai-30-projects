from common import RUN, lesson

def code(o):
    o.write("plantcare/admin.py", '''
from django.contrib import admin

from .models import Crop, Disease


@admin.register(Crop)
class CropAdmin(admin.ModelAdmin):
    list_display = ["name", "local_name"]
    search_fields = ["name", "local_name"]


@admin.register(Disease)
class DiseaseAdmin(admin.ModelAdmin):
    list_display = ["name", "crop", "main_sign"]
    list_filter = ["main_sign", "crop"]
    search_fields = ["name", "signs"]
''')
    o.write("plantcare/management/__init__.py", "")
    o.write("plantcare/management/commands/__init__.py", "")
    o.write("plantcare/management/commands/seed_demo.py", '''
"""Adds sample crops and diseases. Safe to run many times."""
from django.core.management.base import BaseCommand

from plantcare.models import Crop, Disease

CROPS = {"Tomato": "Tamatar", "Potato": "Aloo", "Rice": "Dhan", "Wheat": "Gehun",
         "Cotton": "Kapas", "Chilli": "Mirch", "Mango": "Aam"}

# crop, disease, main sign, how it looks, safe first steps
DISEASES = [
    ("Tomato", "Early blight", "brown", "Brown spots with rings, first on the older, lower leaves.",
     "Remove the affected leaves. Water the soil, not the leaves. Do not grow tomato in the same place every year."),
    ("Tomato", "Yellow leaf curl", "yellow", "Small leaves that turn yellow and curl up. The plant stops growing well.",
     "It is spread by whiteflies. Use yellow sticky traps and remove badly affected plants."),
    ("Tomato", "Powdery mildew", "white", "White, powder-like patches on the leaves.",
     "Give the plants more space and air. Remove the leaves with many patches."),
    ("Potato", "Late blight", "brown", "Dark, wet-looking patches that grow fast in cool and wet weather.",
     "Act quickly and ask an expert the same day. Do not leave affected plants in the field."),
    ("Potato", "Early blight", "brown", "Dry brown spots with rings on older leaves.",
     "Remove affected leaves and use healthy seed potatoes next time."),
    ("Rice", "Brown spot", "brown", "Many small, oval brown spots on the leaves.",
     "Check the soil health. This disease is worse when the plants lack nutrients."),
    ("Rice", "Bacterial leaf blight", "yellow", "Yellow stripes that start at the leaf tip and edges and later dry up.",
     "Drain extra water from the field and do not use too much nitrogen fertiliser."),
    ("Wheat", "Stripe rust", "yellow", "Lines of yellow powder along the leaf, mostly in cool weather.",
     "It spreads with the wind. Tell the local agriculture office early and choose resistant seeds."),
    ("Wheat", "Powdery mildew", "white", "White or grey powder on the leaves and stem.",
     "Do not plant too close together, so air can move between the plants."),
    ("Cotton", "Fusarium wilt", "yellow", "Leaves turn yellow from the edge and the plant droops.",
     "The disease lives in the soil. Change the crop next season and choose resistant seeds."),
    ("Cotton", "Alternaria leaf spot", "brown", "Round brown spots with thin rings.",
     "Remove old plant parts after harvest and keep the plants well fed."),
    ("Chilli", "Powdery mildew", "white", "White powder, mostly on the lower side of the leaf. Leaves may fall.",
     "Give more space between plants and remove fallen leaves."),
    ("Chilli", "Cercospora leaf spot", "brown", "Round spots with a light centre and a dark brown edge.",
     "Remove affected leaves and do not wet the leaves in the evening."),
    ("Mango", "Powdery mildew", "white", "White powder on flowers and young leaves.",
     "Cut crowded branches so that sunlight and air can enter."),
    ("Mango", "Anthracnose", "brown", "Dark brown spots on leaves, flowers and fruit, mostly in wet weather.",
     "Collect fallen leaves and fruit, and cut dead branches."),
]


class Command(BaseCommand):
    help = "Add sample crops and diseases"

    def handle(self, *args, **options):
        for name, local_name in CROPS.items():
            Crop.objects.get_or_create(name=name, defaults={"local_name": local_name})
        for crop, name, main_sign, signs, care in DISEASES:
            Disease.objects.get_or_create(
                crop=Crop.objects.get(name=crop), name=name,
                defaults={"main_sign": main_sign, "signs": signs, "care": care},
            )
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Crop.objects.count()} crops, {Disease.objects.count()} diseases"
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
    code=[("plantcare/admin.py", "@admin.register(Disease)", 5, "Show diseases in the admin", ["`list_display` chooses the columns.", "`list_filter` adds filters on the right.", "`search_fields` adds a search box."]),
          ("plantcare/management/commands/seed_demo.py", "def handle", 8, "Add the sample data", ["`handle` runs when you call the command.", "`get_or_create` avoids duplicate rows.", "Crops come first, because each disease needs a crop."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py createsuperuser", "python manage.py runserver"],
    open="http://127.0.0.1:8000/admin/",
    build=["Register both models in `plantcare/admin.py`.", "Create the folders `plantcare/management/commands/`, each with an empty `__init__.py`.", "Write `seed_demo.py`.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 7 crops, 15 diseases`", "Crops and Diseases are listed in the admin", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("Models are missing in the admin", "Register them in `admin.py` and restart the server.")],
    task=["Register Crop and Disease in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds crops and diseases.", "Add one more crop from the admin panel."],
    done=["You can filter diseases by crop in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Add one crop from your own area with two of its diseases. Check the facts in a farming book or with an expert.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("Why must the crops be added first?", "Each disease has a ForeignKey to a crop.")])
