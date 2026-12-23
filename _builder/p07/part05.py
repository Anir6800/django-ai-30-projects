from common import *


def code(o):
    o.write(M, '''
from django.db import models


class Review(models.Model):
    RATINGS = [(5, "5 - Excellent"), (4, "4 - Good"), (3, "3 - Okay"),
               (2, "2 - Poor"), (1, "1 - Bad")]

    product = models.CharField(max_length=120)
    rating = models.PositiveSmallIntegerField(choices=RATINGS, default=5)
    text = models.TextField("review text")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.product} ({self.rating}/5) #{self.pk}"
''')
    o.run("manage.py", "makemigrations", APP)


LESSON = dict(
    title="Models and migrations",
    goal="Create a database table for product reviews using a Python class.",
    outcomes=["Write a Django model", "Choose the right field types", "Create and apply migrations"],
    analogy="A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved review is one new row.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("Choices", "A fixed list of allowed values, such as ratings from 1 to 5."),
              ("Migration", "A saved list of database changes that Django can apply.")],
    code=[(M, "RATINGS = ", 7, "The fields of a review", ["`choices` allows only ratings from 1 to 5.", "`TextField` has no small length limit.", "`auto_now_add` saves the time automatically."]),
          (M, "class Meta", 5, "Order and name", ["The minus sign sorts newest first.", "`__str__` gives each review a readable name.", "`self.pk` is the row number. It is useful when two reviews look the same."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py shell"],
    build=["Write the `Review` class in `reviews/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and create one review with `Review.objects.create(...)`.", "Type `Review.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying reviews.0001_initial... OK`", "The shell shows `<Review: ZenBeat Earbuds (4/5) #1>`", "The website itself looks the same today"],
    mistakes=[("`no such table: reviews_review`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `reviews` is in `INSTALLED_APPS` and the file is saved."),
              ("`NOT NULL constraint failed`", "Give a value for every field that has no default.")],
    task=["Create a Review model with product, rating, text and created date.", "Allow only ratings from 1 to 5.", "Make and apply the migration.", "Add three reviews using the Django shell."],
    done=["The migration file exists", "Review.objects.count() returns 3"],
    extra="In the shell, find all reviews with a rating of 4 or more using rating__gte=4.",
    quiz=[("What does one model class become?", "One database table."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database."),
          ("What is __str__ for?", "It gives a readable name to the object.")])
code, LESSON = part(code, LESSON)
