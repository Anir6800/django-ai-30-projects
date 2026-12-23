from common import *


def code(o):
    o.write(A, '''
from django.contrib import admin

from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ["product", "rating", "text", "created_at"]
    list_filter = ["rating"]
    search_fields = ["product", "text"]
''')
    o.write("reviews/management/__init__.py", "")
    o.write("reviews/management/commands/__init__.py", "")
    o.write(SEED, '''
"""Adds sample reviews. Safe to run many times. All products and reviews are invented."""
from django.core.management.base import BaseCommand

from reviews.models import Review

# (product, rating, text)
REVIEWS = [
    ("ZenBeat Earbuds", 4, "Sound is clear and the battery lasts about five hours. "
     "The case feels a little cheap, but it closes well."),
    ("ZenBeat Earbuds", 5, "BEST EARBUDS EVER!!! Buy now, buy now! 100% guaranteed amazing sound. "
     "Everyone must buy this!"),
    ("AquaPure Bottle", 5, "Amazing product. Amazing quality. Amazing price. Amazing seller. Must buy!"),
    ("AquaPure Bottle", 3, "Keeps water cold till evening. The lid started leaking after two weeks, "
     "so I keep it straight in my bag."),
    ("LumaDesk Lamp", 5, "Excellent lamp, very happy with this product, fast delivery and best quality, "
     "highly recommended to all."),
    ("LumaDesk Lamp", 5, "Excellent lamp, very happy with the product, fast delivery and best quality, "
     "highly recommended for all."),
    ("LumaDesk Lamp", 4, "Three brightness levels are useful for night study. "
     "The wire is short, so I had to buy an extension."),
    ("SnugFit Backpack", 5, "Worst zip. It broke in one week and the seller refused a refund. Very poor."),
    ("SnugFit Backpack", 4, "Fits a 15 inch laptop and two notebooks. Straps are soft. "
     "The side pocket is too small for my bottle."),
    ("SnugFit Backpack", 1, "Very bad. Do not buy."),
]


class Command(BaseCommand):
    help = "Add sample reviews"

    def handle(self, *args, **options):
        for product, rating, text in REVIEWS:
            Review.objects.get_or_create(product=product, rating=rating, text=text)
        self.stdout.write(self.style.SUCCESS(f"Ready: {Review.objects.count()} reviews"))
''')


LESSON = dict(
    title="Admin panel and sample data",
    goal="Manage reviews in Django's admin panel and fill the database with one command.",
    outcomes=["Create an admin user", "Register a model in the admin", "Write a custom management command"],
    analogy="The admin panel is the staff room of your website. Visitors never see it, but staff can add, change and remove data there.",
    concepts=[("Admin site", "A ready website from Django for managing your tables."),
              ("Superuser", "A user who can do everything in the admin."),
              ("Management command", "Your own `python manage.py something` command.")],
    code=[(A, "@admin.register(Review)", 5, "Show reviews in the admin", ["`list_display` chooses the columns.", "`list_filter` adds a filter on the right.", "`search_fields` adds a search box."]),
          (SEED, "def handle", 4, "Add the sample data", ["`handle` runs when you call the command.", "`get_or_create` avoids duplicate rows.", "All products and reviews are invented for learning."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py createsuperuser", "python manage.py runserver"],
    open=URL + "admin/",
    build=["Register `Review` in `reviews/admin.py`.", "Create the folders `reviews/management/commands/`, each with an empty `__init__.py`.", "Write `seed_demo.py` with 10 invented reviews.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 10 reviews`", "The admin lists the reviews with product and rating", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("Reviews are missing in the admin", "Register the model in `admin.py` and restart the server.")],
    task=["Register Review in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds 10 invented reviews.", "Add one more review from the admin panel."],
    done=["You can filter reviews by rating in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Add 5 more invented reviews: 3 normal and 2 that look suspicious to you.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("What does list_display control?", "The columns shown in the admin list.")])
code, LESSON = part(code, LESSON)
