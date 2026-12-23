from text import K


def code(o):
    o = K.ops(o)
    o.write("movies/models.py", '''
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

GENRES = [
    ("action", "Action"), ("adventure", "Adventure"), ("animation", "Animation"),
    ("comedy", "Comedy"), ("drama", "Drama"), ("family", "Family"), ("horror", "Horror"),
    ("music", "Music"), ("mystery", "Mystery"), ("romance", "Romance"),
    ("science", "Science fiction"),
]
MOODS = [
    ("funny", "Funny"), ("exciting", "Exciting"), ("relaxing", "Relaxing"),
    ("emotional", "Emotional"), ("inspiring", "Inspiring"), ("romantic", "Romantic"),
    ("scary", "Scary"), ("thoughtful", "Thoughtful"),
]
LANGUAGES = [
    ("hi", "Hindi"), ("en", "English"), ("ta", "Tamil"), ("te", "Telugu"),
    ("ml", "Malayalam"), ("bn", "Bengali"),
]


class Movie(models.Model):
    title = models.CharField(max_length=120)
    genre = models.CharField(max_length=20, choices=GENRES, default="comedy")
    moods = models.CharField(
        max_length=100, blank=True, help_text="Separated by commas. Example: funny, relaxing",
    )
    language = models.CharField(max_length=2, choices=LANGUAGES, default="hi")
    minutes = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(400)],
        help_text="Length of the film",
    )
    year = models.PositiveSmallIntegerField(
        null=True, blank=True, validators=[MinValueValidator(1888), MaxValueValidator(2100)],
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
    o.run("manage.py", "makemigrations", "movies")


LESSON = K.lesson(
    title="Models and migrations",
    goal="Create a database table for films using a Python class.",
    outcomes=["Write a Django model", "Choose the right field types", "Create and apply migrations"],
    analogy="Think of the board outside a cinema hall. Every film has the same boxes: title, language, length. The model is the empty board, and each saved film fills one board.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("Field", "One column, such as short text, long text or a number."),
              ("Migration", "A saved list of database changes that Django can apply.")],
    code=[("movies/models.py", "MOODS = [", 5, "Fixed lists", ["The first word is saved, the second is shown to people.", "With fixed words the program can compare your mood with a film."]),
          ("movies/models.py", "minutes = models", 7, "Numbers with limits", ["A film must have 1 to 400 minutes.", "`null=True` allows an empty year.", "The first known films are from about 1888."]),
          ("movies/models.py", "def mood_list", 2, "Text becomes a list", ["`funny, relaxing` becomes a list with two moods.", "Every part of the app uses this one function."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py shell"],
    build=["Write the `GENRES`, `MOODS` and `LANGUAGES` lists in `movies/models.py`.", "Write the `Movie` class.", "Run `python manage.py makemigrations`, then `python manage.py migrate`.", "Open `python manage.py shell` and type `Movie.objects.create(title=\"The Slow Robot\", minutes=88)`.", "Type `Movie.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying movies.0001_initial... OK`", "The shell shows `<QuerySet [<Movie: The Slow Robot>]>`", "The website itself looks the same today"],
    mistakes=[("`no such table: movies_movie`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `movies` is in `INSTALLED_APPS` and the file is saved."),
              ("`NOT NULL constraint failed: movies_movie.minutes`", "Every film needs `minutes`. Add it to `create(...)`.")],
    task=["Create a Movie model with title, genre, moods, language, minutes, year and description.", "Write the lists of genres, moods and languages.", "Make and apply the migration.", "Add three films using the Django shell."],
    done=["The migration file exists", "Movie.objects.count() returns 3"],
    extra="In the shell, find all films shorter than 100 minutes using minutes__lt.",
    quiz=[("What does one model class become?", "One database table."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database."),
          ("What does choices do in a field?", "It allows only values from a fixed list.")])
