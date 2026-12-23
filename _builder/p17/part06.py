from kit import RUN, HOST
from text import K

ROWS = '''
    # name, muscle, level, equipment, minutes, low impact, avoid for, how to
    ("Chair Sit to Stand", "legs", 1, "none", 4, True, ["knee"], "Sit on a strong chair. Stand up slowly, then sit down slowly."),
    ("Standing Calf Raise", "legs", 1, "none", 3, True, [], "Hold a wall. Lift your heels slowly, then lower them."),
    ("Glute Bridge", "legs", 1, "mat", 4, True, ["back"], "Lie on your back with bent knees. Lift your hips and lower them slowly."),
    ("Wall Sit", "legs", 1, "none", 3, True, ["knee"], "Lean on a wall and slide down a little. Hold for 10 to 20 seconds."),
    ("Squat", "legs", 2, "none", 5, True, ["knee", "back"], "Feet as wide as your shoulders. Sit back as if there is a chair, then stand."),
    ("Low Step Up", "legs", 2, "none", 5, True, ["knee"], "Step onto a low, stable step and down again. Change legs."),
    ("Band Side Step", "legs", 2, "band", 4, True, ["knee"], "Put the band around your legs and take small steps to the side."),
    ("Reverse Lunge", "legs", 3, "none", 5, True, ["knee"], "Step back, bend both knees a little, and come back. Change legs."),
    ("Standing Knee Lift", "core", 1, "none", 3, True, [], "Hold a wall. Lift one knee slowly, lower it, and change sides."),
    ("Dead Bug", "core", 1, "mat", 4, True, ["back"], "Lie on your back. Lower one arm and the opposite leg slowly, then change."),
    ("Seated Lean Back", "core", 1, "none", 3, True, ["back"], "Sit tall on a chair. Lean back a little, hold, and come up."),
    ("Knee Plank", "core", 2, "mat", 3, True, ["back", "shoulder", "wrist", "knee"], "Rest on your arms and knees. Keep your body straight for 10 to 20 seconds."),
    ("Plank", "core", 3, "mat", 3, True, ["back", "shoulder", "wrist"], "Rest on your arms and toes. Keep your body straight and breathe."),
    ("Wall Push-up", "upper", 1, "none", 4, True, ["shoulder", "wrist"], "Put your hands on a wall. Bend your arms, then push back slowly."),
    ("Shoulder Blade Squeeze", "upper", 1, "none", 3, True, [], "Sit tall. Pull your shoulder blades together, hold, and relax."),
    ("Band Row", "upper", 1, "band", 4, True, ["shoulder", "wrist", "back"], "Fix the band in front of you. Pull your elbows back slowly."),
    ("Dumbbell Curl", "upper", 1, "dumbbell", 4, True, ["wrist"], "Use a light weight. Bend your arms slowly and lower them slowly."),
    ("Knee Push-up", "upper", 2, "mat", 4, True, ["shoulder", "wrist", "knee"], "Hands and knees on the mat. Bend your arms, then push up."),
    ("Dumbbell Row", "upper", 2, "dumbbell", 4, True, ["shoulder", "wrist", "back"], "Rest one hand on a chair. Pull the weight to your side slowly."),
    ("Dumbbell Shoulder Press", "upper", 2, "dumbbell", 4, True, ["shoulder", "wrist", "back"], "Sit tall. Push light weights up slowly and lower them."),
    ("Walking on the Spot", "cardio", 1, "none", 5, True, [], "Walk without moving forward. Swing your arms and breathe normally."),
    ("Seated March", "cardio", 1, "none", 4, True, [], "Sit tall on a chair and lift your feet one by one."),
    ("Step Touch", "cardio", 1, "none", 5, True, ["knee"], "Step to the side and bring your feet together. Change direction."),
    ("Jumping Jacks", "cardio", 2, "none", 3, False, ["knee", "back", "shoulder"], "Jump your feet apart and lift your arms, then come back."),
    ("High Knees", "cardio", 2, "none", 3, False, ["knee", "back"], "Run on the spot and lift your knees. Land softly."),
    ("Rope Jumps Without a Rope", "cardio", 3, "none", 4, False, ["knee", "back", "wrist"], "Make small jumps and turn your hands as if you hold a rope."),
    ("Calf Stretch", "stretch", 1, "none", 3, True, [], "Hands on a wall, one foot back. Press the heel down gently."),
    ("Ankle Circles", "stretch", 1, "none", 3, True, [], "Sit on a chair. Lift one foot and draw slow circles."),
    ("Chest Stretch", "stretch", 1, "none", 3, True, ["shoulder"], "Hold a door frame and turn your body away gently."),
    ("Seated Leg Stretch", "stretch", 1, "mat", 3, True, ["back"], "Sit with one leg straight. Lean forward a little and breathe."),
    ("Cat and Cow", "stretch", 1, "mat", 3, True, ["knee", "wrist", "back"], "On hands and knees, round your back slowly, then lower it."),
    ("Child's Pose", "stretch", 1, "mat", 3, True, ["knee", "back"], "Sit on your heels, lean forward and rest your arms on the mat."),
'''

def code(o):
    o.write("fitness/admin.py", '''
from django.contrib import admin

from .models import Exercise


@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ["name", "muscle", "level", "equipment", "low_impact"]
    list_filter = ["muscle", "level", "equipment", "low_impact"]
    search_fields = ["name", "how_to"]
''')
    o.write("fitness/management/__init__.py", "")
    o.write("fitness/management/commands/__init__.py", "")
    o.write(K.SEED, '''
"""Adds sample exercises. Safe to run many times.

This is a small list for learning Django. A real fitness app needs exercises checked by a trainer.
"""
from django.core.management.base import BaseCommand

from fitness.models import Exercise

EXERCISES = [''' + ROWS + ''']


class Command(BaseCommand):
    help = "Add sample exercises"

    def handle(self, *args, **options):
        fields = ["muscle", "level", "equipment", "minutes",
                  "low_impact", "avoid_for", "how_to"]
        for name, *values in EXERCISES:
            Exercise.objects.get_or_create(name=name, defaults=dict(zip(fields, values)))
        self.stdout.write(self.style.SUCCESS(f"Ready: {len(EXERCISES)} exercises"))
''')

LESSON = dict(
    title="Admin panel and sample data",
    goal="Manage your data in Django's admin panel and fill the database with one command.",
    outcomes=["Create an admin user", "Register a model in the admin", "Write a custom management command"],
    analogy="The admin panel is the staff room of your website. Visitors never see it, but staff can add, change and remove data there.",
    concepts=[("Admin site", "A ready website from Django for managing your tables."),
              ("Superuser", "A user who can do everything in the admin."),
              ("Management command", "Your own `python manage.py something` command.")],
    code=[("fitness/admin.py", "@admin.register(Exercise)", 5, "Show exercises in the admin", ["`list_display` chooses the columns.", "`list_filter` adds filters on the right.", "`search_fields` adds a search box."]),
          (K.SEED, "def handle", 6, "Add the sample data", ["`*values` takes all values after the name.", "`zip` joins field names and values.", "`get_or_create` avoids duplicate rows."])],
    run=RUN[:3] + ["python manage.py createsuperuser", RUN[3]],
    open=f"{HOST}/admin/",
    build=["Register the model in `fitness/admin.py`.", "Create the folders `fitness/management/commands/`, each with an empty `__init__.py`.", "Write `seed_demo.py`.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 32 exercises`", "Exercises are listed in the admin with muscle and level", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("The model is missing in the admin", "Register it in `admin.py` and restart the server.")],
    task=["Register Exercise in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds the sample exercises.", "Filter the admin list to see only low-impact exercises."],
    done=["You can search exercises in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Add 3 yoga stretches. Ask a trainer or teacher which sore areas should avoid them.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("What does list_filter add?", "Filters on the right side of the admin list.")])
