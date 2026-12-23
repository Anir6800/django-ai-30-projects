from text import K


def code(o):
    o = K.ops(o)
    o.write("books/admin.py", '''
from django.contrib import admin

from .models import Book


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ["title", "author", "genre", "moods", "year"]
    list_filter = ["genre"]
    search_fields = ["title", "author", "description"]
''')
    o.write("books/management/__init__.py", "")
    o.write("books/management/commands/__init__.py", "")
    o.write("books/management/commands/seed_demo.py", '''
"""Adds old, public-domain books. The descriptions are our own words. Safe to run many times."""
from django.core.management.base import BaseCommand

from books.models import Book

# title | author | genre | moods | year | description
BOOKS = """
The Adventures of Sherlock Holmes | Arthur Conan Doyle | mystery | exciting, thoughtful | 1892 | Twelve short cases. A detective solves them by looking at small details that others miss.
The Hound of the Baskervilles | Arthur Conan Doyle | mystery | exciting, dark | 1902 | A rich family fears an old story about a giant dog. Holmes looks for the real criminal.
Treasure Island | Robert Louis Stevenson | adventure | exciting | 1883 | A boy finds a map and sails to an island with sailors he cannot fully trust.
Around the World in Eighty Days | Jules Verne | adventure | exciting, funny | 1872 | A very exact man makes a bet that he can travel around the world in eighty days.
The Jungle Book | Rudyard Kipling | adventure | exciting, warm | 1894 | Stories about animals and about Mowgli, a boy who grows up with wolves in an Indian forest.
The Adventures of Tom Sawyer | Mark Twain | adventure | funny, warm | 1876 | A clever boy in a small river town gets into trouble and finds his way out again.
Twenty Thousand Leagues Under the Seas | Jules Verne | science | exciting, magical | 1870 | Three men travel below the sea in the secret submarine of Captain Nemo.
The Time Machine | H. G. Wells | science | thoughtful, dark | 1895 | An inventor visits a far future and finds two very different groups of people.
The War of the Worlds | H. G. Wells | science | exciting, dark | 1898 | Visitors from Mars attack, and one man tries to stay alive and find his wife.
The Invisible Man | H. G. Wells | science | dark, exciting | 1897 | A scientist makes himself invisible, but he cannot change back.
Frankenstein | Mary Shelley | science | dark, thoughtful | 1818 | A student gives life to a creature and then runs away from what he has made.
Dracula | Bram Stoker | horror | dark, exciting | 1897 | Friends read each other's diaries and letters to stop a dangerous count.
Strange Case of Dr Jekyll and Mr Hyde | Robert Louis Stevenson | horror | dark, thoughtful | 1886 | A lawyer tries to understand the link between a kind doctor and a cruel stranger.
Alice's Adventures in Wonderland | Lewis Carroll | fantasy | funny, magical | 1865 | A girl follows a white rabbit into a world where nothing follows the normal rules.
The Wonderful Wizard of Oz | L. Frank Baum | fantasy | magical, warm | 1900 | A storm carries Dorothy to a strange land. With new friends she looks for the way home.
A Christmas Carol | Charles Dickens | fantasy | warm, magical | 1843 | In one night, three ghosts show a selfish man what kind of person he has become.
Pride and Prejudice | Jane Austen | romance | warm, funny | 1813 | Elizabeth and Mr Darcy judge each other too quickly and learn to look again.
Jane Eyre | Charlotte Bronte | romance | thoughtful, dark | 1847 | A poor and brave teacher finds love in a house that hides a secret.
Little Women | Louisa May Alcott | family | warm, calm | 1868 | Four sisters grow up, dream about the future and help each other in hard times.
Anne of Green Gables | L. M. Montgomery | family | warm, funny | 1908 | A talkative orphan girl changes the quiet life of a brother and sister on a farm.
The Secret Garden | Frances Hodgson Burnett | family | calm, warm | 1911 | A lonely girl finds a locked garden. Caring for it helps her and her cousin to heal.
Three Men in a Boat | Jerome K. Jerome | humour | funny, calm | 1889 | Three friends and a dog take a boat trip. Almost everything goes wrong.
Gitanjali | Rabindranath Tagore | ideas | calm, thoughtful | 1910 | Short poems about life, nature and devotion by a great Indian poet.
Meditations | Marcus Aurelius | ideas | calm, thoughtful | | Private notes of a Roman emperor about staying calm, fair and strong.
"""


class Command(BaseCommand):
    help = "Add sample books"

    def handle(self, *args, **options):
        for line in BOOKS.strip().splitlines():
            title, author, genre, moods, year, text = [x.strip() for x in line.split("|")]
            Book.objects.get_or_create(title=title, defaults={
                "author": author, "genre": genre, "moods": moods,
                "year": year or None, "description": text,
            })
        genres = Book.objects.values("genre").order_by("genre").distinct().count()
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Book.objects.count()} books, {genres} genres"
        ))
''')


LESSON = K.lesson(
    title="Admin panel and sample data",
    goal="Manage your books in Django's admin panel and fill the library with one command.",
    outcomes=["Create an admin user", "Register a model in the admin", "Write a custom management command"],
    analogy="The admin panel is the desk of the librarian. Readers walk between the shelves, but only the librarian adds new books and corrects the cards.",
    concepts=[("Admin site", "A ready website from Django for managing your tables."),
              ("Management command", "Your own `python manage.py something` command."),
              ("Public domain", "Very old works that everyone may use. We still write the descriptions ourselves.")],
    code=[("books/admin.py", "@admin.register(Book)", 5, "Show books in the admin", ["`list_display` chooses the columns.", "`list_filter` adds a filter on the right.", "`search_fields` adds a search box."]),
          ("books/management/commands/seed_demo.py", "def handle", 7, "Add the sample data", ["One text line becomes one book.", "`get_or_create` avoids duplicate rows.", "`year or None` saves an empty year as no value."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py createsuperuser", "python manage.py runserver"],
    open="http://127.0.0.1:8000/admin/",
    build=["Register `Book` in `books/admin.py`.", "Create the folders `books/management/commands/`, each with an empty `__init__.py`.", "Write `seed_demo.py` with one line for each book.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 24 books, 9 genres`", "Books are listed in the admin", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("`not enough values to unpack`", "Each line needs five `|` signs, even when a part is empty.")],
    task=["Register Book in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds sample books.", "Add one more book from the admin panel."],
    done=["You can search books in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Add three books that you like. Describe them in your own words.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("Why do we write our own descriptions?", "The text on a book cover belongs to the publisher.")])
