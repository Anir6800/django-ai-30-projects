"""Makes one full list of suggestions and saves it."""
from books.models import Book, Suggestion

from .ai import get_note
from .recommender import recommend


def make_suggestion(user, moods=(), genre=""):
    books = Book.objects.visible_to(user)
    if genre:
        books = books.filter(genre=genre)
    readings = user.readings.select_related("book")
    items = recommend(books, readings, moods)
    liked = [reading.book.title for reading in readings if (reading.rating or 0) >= 4]
    note, source = get_note(items, liked[:5])
    return Suggestion.objects.create(
        owner=user, moods=list(moods), genre=genre,
        items=items, note=note, note_source=source,
    )
