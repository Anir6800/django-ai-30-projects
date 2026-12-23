from kit import RUN, HOST
from text import K

def code(o):
    o.write("exchange/admin.py", '''
from django.contrib import admin

from .models import Skill


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "created_at"]
    list_filter = ["category"]
    search_fields = ["name", "description"]
''')
    o.write("exchange/management/__init__.py", "")
    o.write("exchange/management/commands/__init__.py", "")
    o.write(K.SEED, '''
"""Adds sample skills. Safe to run many times."""
from django.core.management.base import BaseCommand

from exchange.models import Skill

SKILLS = [
    ("Spoken English", "language", "Speak in simple sentences about your day, college and plans.", "Introduce yourself in five sentences"),
    ("Hindi", "language", "Read signs and hold a short friendly talk.", "Greetings and numbers from 1 to 20"),
    ("French Basics", "language", "Greet people and order food in French.", "Ten useful words and how to say them"),
    ("Sign Language Basics", "language", "Use simple signs to greet and introduce yourself.", "The signs for the letters of your name"),
    ("Guitar", "art", "Play simple songs with a few chords.", "How to hold the guitar and two easy chords"),
    ("Pencil Sketching", "art", "Draw faces and objects with light and shadow.", "Draw a cup with three shades"),
    ("Photography", "art", "Take clear phone photos with good light.", "Ten photos of one object near a window"),
    ("Kathak Basics", "art", "Learn basic steps, hand positions and rhythm.", "Standing position and the first rhythm"),
    ("Python Programming", "tech", "Write small programs with loops and functions.", "Install Python and write a number game"),
    ("Excel", "tech", "Use formulas, filters and charts for college data.", "Make a marks sheet with SUM and AVERAGE"),
    ("Web Page Design", "tech", "Build a simple page with HTML and CSS.", "Make a page about your favourite place"),
    ("Cooking Dal and Rice", "life", "Cook a complete simple meal on one stove.", "Wash, measure and boil rice correctly"),
    ("Stitching Repairs", "life", "Fix buttons, hems and small holes yourself.", "Sew on one button in two ways"),
    ("Bicycle Repair", "life", "Fix a flat tyre and adjust the brakes.", "Remove the wheel and find the hole"),
    ("Chess", "sport", "Know the rules, simple openings and checkmates.", "How each piece moves, then a small game"),
    ("Badminton", "sport", "Serve, move and keep a rally going.", "Grip, footwork and ten easy serves"),
]


class Command(BaseCommand):
    help = "Add sample skills"

    def handle(self, *args, **options):
        for name, category, description, first_session in SKILLS:
            Skill.objects.get_or_create(name=name, defaults={
                "category": category, "description": description,
                "first_session": first_session,
            })
        self.stdout.write(self.style.SUCCESS(f"Ready: {Skill.objects.count()} skills"))
''')

LESSON = dict(
    title="Admin panel and sample data",
    goal="Manage your data in Django's admin panel and fill the database with one command.",
    outcomes=["Create an admin user", "Register a model in the admin", "Write a custom management command"],
    analogy="The admin panel is the staff room of your website. Visitors never see it, but staff can add, change and remove data there.",
    concepts=[("Admin site", "A ready website from Django for managing your tables."),
              ("Superuser", "A user who can do everything in the admin."),
              ("Management command", "Your own `python manage.py something` command.")],
    code=[("exchange/admin.py", "@admin.register(Skill)", 5, "Show skills in the admin", ["`list_display` chooses the columns.", "`list_filter` adds a filter on the right.", "`search_fields` adds a search box."]),
          (K.SEED, "def handle", 7, "Add the sample data", ["`handle` runs when you call the command.", "`get_or_create` avoids duplicate rows.", "`defaults` are used only for a new row."])],
    run=RUN[:3] + ["python manage.py createsuperuser", RUN[3]],
    open=f"{HOST}/admin/",
    build=["Register the model in `exchange/admin.py`.", "Create the folders `exchange/management/commands/`, each with an empty `__init__.py`.", "Write `seed_demo.py`.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 16 skills`", "Skills are listed in the admin with their category", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("The model is missing in the admin", "Register it in `admin.py` and restart the server.")],
    task=["Register Skill in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds 16 skills.", "Add one more skill from the admin panel."],
    done=["You can search skills in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Add 5 more skills that students in your college could teach.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("What does list_display control?", "The columns shown in the admin list.")])
