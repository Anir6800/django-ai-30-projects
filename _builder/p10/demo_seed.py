from django.contrib.auth.models import User
from books.models import Book, Reading
from books.services.suggest import make_suggestion

user = User.objects.create_user("demo", password="demo-pass-123")
Book.objects.create(owner=user, title="My College Diary (sample)", author="Demo Student", genre="family", moods="warm, funny",
    description="An invented sample book that shows how a private book looks. Only the demo account can see it.")
for title, status, rating in [("Gitanjali", "finished", 4), ("Frankenstein", "finished", 3), ("Little Women", "finished", 2), ("Treasure Island", "finished", 5),
        ("The Adventures of Sherlock Holmes", "finished", 5), ("The Time Machine", "finished", 4), ("Dracula", "reading", None), ("The Jungle Book", "want", None), ("Jane Eyre", "want", None)]:
    Reading.objects.create(owner=user, book=Book.objects.get(title=title), status=status, rating=rating)
for moods in [["calm"], ["funny", "warm"], ["exciting"]]:
    make_suggestion(user, moods)
