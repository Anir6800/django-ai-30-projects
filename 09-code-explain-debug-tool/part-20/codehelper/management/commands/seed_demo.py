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
            Snippet.objects.get_or_create(title=title, owner=None, defaults=values)
        self.stdout.write(self.style.SUCCESS(f"Ready: {Snippet.objects.count()} snippets"))
