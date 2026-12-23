from common import *


def code(o):
    o.write(A, '''
from django.contrib import admin

from .models import Snippet


@admin.register(Snippet)
class SnippetAdmin(admin.ModelAdmin):
    list_display = ["title", "goal", "created_at"]
    search_fields = ["title", "code"]
''')
    o.write("codehelper/management/__init__.py", "")
    o.write("codehelper/management/commands/__init__.py", "")
    o.write(SEED, '''
"""Adds sample snippets. Safe to run many times. Most of them have a mistake on purpose."""
from django.core.management.base import BaseCommand

from codehelper.models import Snippet

# (title, goal, code)
SNIPPETS = [
    ("Average of marks", "Find the average of three marks", """def average(marks):
    total = 0
    for mark in marks:
        total += mark
    return total / len(marks)


print(average([72, 85, 64]))
"""),
    ("Greeting with a missing colon", "Say hello to a student", """def greet(name)
    print("Hello", name)


greet("Asha")
"""),
    ("Circle area with unused names", "Print the area of a circle", """import math
import random


def area(radius):
    diameter = radius * 2
    return math.pi * radius ** 2


print(area(5))
"""),
    ("Countdown that never stops", "Count down from 5 to 1", """count = 5
while True:
    print(count)
    count = count - 1
"""),
    ("Shopping list that remembers", "Add one item to a new list", """def add_item(item, items=[]):
    items.append(item)
    return items


print(add_item("milk"))
print(add_item("bread"))
"""),
    ("Bill with a typing mistake", "Add tax to a bill", """price = 250
quantity = 3
total = price * quantity
bill = totl + total * 0.05
print("Pay", bill)
"""),
    ("Safe division", "Divide two numbers", """def divide(a, b):
    try:
        return a / b
    except:
        return None


result = divide(10, 0)
if result == None:
    print("Cannot divide by zero")
"""),
    ("Biggest number", "Find the biggest number in a list", """def biggest(numbers):
    max = numbers[0]
    for number in numbers:
        if number > max:
            max = number
    return max
    print("Done")


print(biggest([4, 19, 7]))
"""),
]


class Command(BaseCommand):
    help = "Add sample snippets"

    def handle(self, *args, **options):
        for title, goal, code in SNIPPETS:
            values = {"goal": goal, "code": code.strip()}
            Snippet.objects.get_or_create(title=title, defaults=values)
        self.stdout.write(self.style.SUCCESS(f"Ready: {Snippet.objects.count()} snippets"))
''')


LESSON = dict(
    title="Admin panel and sample data",
    goal="Manage snippets in Django's admin panel and fill the database with one command.",
    outcomes=["Create an admin user", "Register a model in the admin", "Write a custom management command"],
    analogy="The admin panel is the staff room of your website. Visitors never see it, but staff can add, change and remove data there.",
    concepts=[("Admin site", "A ready website from Django for managing your tables."),
              ("Superuser", "A user who can do everything in the admin."),
              ("Management command", "Your own `python manage.py something` command.")],
    code=[(A, "@admin.register(Snippet)", 4, "Show snippets in the admin", ["`list_display` chooses the columns.", "`search_fields` adds a search box."]),
          (SEED, "def handle", 5, "Add the sample data", ["`handle` runs when you call the command.", "`get_or_create` avoids duplicate rows.", "Seven samples have a mistake on purpose, so we can find it later."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py createsuperuser", "python manage.py runserver"],
    open=URL + "admin/",
    build=["Register `Snippet` in `codehelper/admin.py`.", "Create the folders `codehelper/management/commands/`, each with an empty `__init__.py`.", "Write `seed_demo.py` with 8 snippets.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 8 snippets`", "The admin lists the snippets with title and goal", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("Snippets are missing in the admin", "Register the model in `admin.py` and restart the server.")],
    task=["Register Snippet in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds 8 snippets.", "Add one more snippet from the admin panel."],
    done=["You can search snippets in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Add 2 more snippets with mistakes that you made while learning Python.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("What does list_display control?", "The columns shown in the admin list.")])
code, LESSON = part(code, LESSON)
