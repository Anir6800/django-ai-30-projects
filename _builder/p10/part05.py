from text import K


def code(o):
    o = K.ops(o)
    o.write("books/models.py", '''
from django.db import models

GENRES = [
    ("adventure", "Adventure"), ("mystery", "Mystery"), ("science", "Science fiction"),
    ("fantasy", "Fantasy"), ("horror", "Horror"), ("romance", "Romance"),
    ("family", "Family story"), ("humour", "Humour"), ("ideas", "Poetry and ideas"),
]
MOODS = [
    ("exciting", "Exciting"), ("dark", "Dark"), ("funny", "Funny"), ("warm", "Warm"),
    ("calm", "Calm"), ("thoughtful", "Thoughtful"), ("magical", "Magical"),
]


class Book(models.Model):
    title = models.CharField(max_length=120)
    author = models.CharField(max_length=120, blank=True)
    genre = models.CharField(max_length=20, choices=GENRES, default="adventure")
    moods = models.CharField(
        max_length=100, blank=True, help_text="Separated by commas. Example: warm, funny",
    )
    year = models.PositiveSmallIntegerField(
        null=True, blank=True, help_text="First published. Leave empty if not known.",
    )
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["title", "id"]

    def __str__(self):
        return self.title

    def mood_list(self):
        return [mood.strip() for mood in self.moods.split(",") if mood.strip()]
''')
    o.run("manage.py", "makemigrations", "books")


LESSON = K.lesson(
    title="Models and migrations",
    goal="Create a database table for books using a Python class.",
    outcomes=["Write a Django model", "Choose the right field types", "Create and apply migrations"],
    analogy="A library keeps one card for each book. Every card has the same boxes: title, author, type. The model is the empty card, and each saved book is one filled card.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("Field", "One column, such as short text, long text or a number."),
              ("Migration", "A saved list of database changes that Django can apply.")],
    code=[("books/models.py", "GENRES = [", 9, "Fixed lists", ["The first word is saved, the second is shown to people.", "With fixed words we can compare two books easily."]),
          ("books/models.py", "class Book", 11, "The Book table", ["`choices` allows only genres from our list.", "`null=True` is for numbers that may be empty. Very old books have no exact year."]),
          ("books/models.py", "def mood_list", 2, "Text becomes a list", ["`warm, funny` becomes a list with two moods.", "Every part of the app uses this one function."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py shell"],
    build=["Write the `GENRES` and `MOODS` lists in `books/models.py`.", "Write the `Book` class.", "Run `python manage.py makemigrations`, then `python manage.py migrate`.", "Open `python manage.py shell` and type `Book.objects.create(title=\"The Jungle Book\")`.", "Type `Book.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying books.0001_initial... OK`", "The shell shows `<QuerySet [<Book: The Jungle Book>]>`", "The website itself looks the same today"],
    mistakes=[("`no such table: books_book`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `books` is in `INSTALLED_APPS` and the file is saved."),
              ("The shell shows `<Book: Book object (1)>`", "Write the `__str__` method and restart the shell.")],
    task=["Create a Book model with title, author, genre, moods, year and description.", "Write the lists of genres and moods.", "Make and apply the migration.", "Add three books using the Django shell."],
    done=["The migration file exists", "Book.objects.count() returns 3"],
    extra="In the shell, find all books published before 1900 using year__lt.",
    quiz=[("What does one model class become?", "One database table."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database."),
          ("What does choices do in a field?", "It allows only values from a fixed list.")])
