def code(o):
    o.write("docs/admin.py", '''
from django.contrib import admin

from .models import Category, Document


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ["name"]


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ["title", "category", "created_at"]
    list_filter = ["category"]
    search_fields = ["title", "text"]
''')
    o.write("docs/management/__init__.py", "")
    o.write("docs/management/commands/__init__.py", "")
    o.write("docs/management/commands/seed_demo.py", '''
"""Adds sample categories and documents. Safe to run many times."""
from django.core.management.base import BaseCommand

from docs.models import Category, Document

# (category, title, text). We wrote these for this project.
# The college, the survey and all numbers in them are made up.
DOCUMENTS = [
    ("Study material", "How solar panels make electricity",
     "A solar panel changes sunlight into electricity. It has no moving parts, so it works silently and needs little care. "
     "Most solar panels are made of many small solar cells. Each solar cell is made from silicon. "
     "Silicon is a semiconductor, which means it can carry electricity under some conditions. "
     "When sunlight hits a solar cell, the light gives energy to electrons in the silicon. "
     "The electrons begin to move, and moving electrons are an electric current.\\n\\n"
     "Solar panels produce direct current. Most machines at home use alternating current. "
     "A device called an inverter changes the direct current into alternating current. "
     "The amount of electricity depends on sunlight, temperature and the angle of the panel. "
     "Dust on a solar panel blocks sunlight, so panels must be cleaned often. "
     "Solar panels do not make electricity at night. For this reason, many homes use batteries or stay connected to the public electricity grid. "
     "A battery stores extra energy during the day and gives it back at night."),
    ("Rules", "Library rules for students",
     "These are the rules of a made-up college library. Every student must show the library card at the entrance. "
     "The library is open from 9 in the morning to 8 in the evening on working days. "
     "A student can borrow four books at one time. Each book can be kept for 14 days. "
     "A student can renew a book one time if no other student has reserved it. "
     "The late fine is two rupees per day for each book.\\n\\n"
     "Reference books and magazines cannot be taken home. Students can read them only inside the library. "
     "A student who loses a book must buy the same book or pay its price. "
     "Bags must be kept in the lockers near the entrance. The library is not responsible for money left in lockers. "
     "Please keep your phone silent and speak softly. Food is not allowed near books or computers. "
     "Library computers are for study work only, and each student can use a computer for one hour. "
     "Final year students can borrow two extra books during project work."),
    ("Reports", "Water use in our college hostel",
     "This sample report uses made-up numbers. The student team measured water use in the hostel for four weeks. "
     "The hostel has 200 students. Before the project, the hostel used 30,000 litres of water every day. "
     "This is 150 litres for each student. The team checked every tap and found 18 leaking taps. "
     "Leaking taps wasted about 2,400 litres of water per day.\\n\\n"
     "The team repaired all leaking taps in the first week. In the second week, the team put small posters near the washing area. "
     "In the third week, the hostel began to use water from the kitchen for the garden. "
     "At the end of the project, water use was 24,000 litres every day. Water use fell by 20 percent. "
     "Most of the saving came from the repaired taps and from the garden change. "
     "The team recommends a tap check every month. The team also recommends a water meter on each floor, "
     "because a meter shows a leak quickly. The cost of the repairs was small when compared with the water saved."),
    ("Study material", "Why every computer needs a backup",
     "A backup is a second copy of your files, kept in a different place. Computers can fail without any warning. "
     "A hard disk can break, a laptop can be stolen, and a person can delete a folder by mistake. "
     "Harmful software called ransomware can lock files and ask for money. A good backup solves all these problems, "
     "because you can restore the files from the copy.\\n\\n"
     "A popular plan is the three two one rule. Keep three copies of important files, use two different kinds of storage, "
     "and keep one copy in another place. For example, a student can keep project files on a laptop, on an external disk and in cloud storage. "
     "A backup on the same disk is not a real backup, because both copies are lost when the disk breaks. "
     "Backups should be automatic, because people forget to copy files by hand. "
     "It is also important to test a backup. Try to restore one file every month. "
     "If the restore works, you can trust the backup. An external disk should be disconnected after the backup, "
     "so ransomware cannot reach the copy."),
    ("Reports", "One month without plastic in the canteen",
     "This sample report describes a made-up college canteen. For one month, the canteen stopped using plastic cups, plates and spoons. "
     "The canteen bought 300 steel plates and 300 steel cups before the month started. "
     "Before the change, the canteen threw away 12 kilograms of plastic every day. "
     "During the month, plastic waste fell to 2 kilograms every day. The remaining plastic came from packets of food.\\n\\n"
     "Washing was the main problem. Two more workers were needed to wash the steel plates in the lunch break. "
     "The canteen also used more water for washing. The steel plates cost more on the first day, "
     "but the canteen saved money on plastic plates after that. "
     "Students answered a short survey at the end. Out of 250 students, 200 students liked the steel plates. "
     "Some students asked for a faster washing area, because clean plates were not ready at busy times. "
     "The report suggests a second washing area and a small discount for students who bring their own cup."),
]


class Command(BaseCommand):
    help = "Add sample categories and documents"

    def handle(self, *args, **options):
        for category_name, title, text in DOCUMENTS:
            category, _ = Category.objects.get_or_create(name=category_name)
            Document.objects.get_or_create(
                title=title, defaults={"category": category, "text": text}
            )
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Category.objects.count()} categories, {Document.objects.count()} documents"
        ))
''')

LESSON = dict(
    title="Admin panel and sample data",
    goal="Manage your data in Django's admin panel and fill the database with one command.",
    outcomes=["Create an admin user", "Register models in the admin", "Write a custom management command"],
    analogy="The admin panel is the staff room of your website. Visitors never see it, but staff can add, change and remove data there.",
    concepts=[("Admin site", "A ready website from Django for managing your tables."),
              ("Superuser", "A user who can do everything in the admin."),
              ("Management command", "Your own `python manage.py something` command.")],
    code=[("docs/admin.py", "@admin.register(Document)", 5, "Show documents in the admin", ["`list_display` chooses the columns.", "`list_filter` adds a filter on the right.", "`search_fields` adds a search box."]),
          ("docs/management/commands/seed_demo.py", "def handle", 6, "Add the sample data", ["`handle` runs when you call the command.", "`get_or_create` avoids duplicate rows.", "The category is created first, because the document needs it."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py createsuperuser", "python manage.py runserver"],
    open="http://127.0.0.1:8000/admin/",
    build=["Register both models in `docs/admin.py`.", "Create the folders `docs/management/commands/`. Put an empty `__init__.py` in `management` and in `commands`.", "Write `seed_demo.py` with 5 short documents.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 3 categories, 5 documents`", "Categories and Documents are listed in the admin", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("Models are missing in the admin", "Register them in `admin.py` and restart the server.")],
    task=["Register Category and Document in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds categories and documents.", "Add one more document from the admin panel."],
    done=["You can filter documents by category in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Write one short document about your favourite topic and add it to the sample data.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("What does list_display control?", "The columns shown in the admin list.")])
