from common import L16, M16, PAGES_SNIP, pagination
from text import K


def code(o):
    o = K.ops(o)
    V = "books/views.py"
    o.replace(V, "from django.shortcuts", "from django.core.paginator import Paginator\nfrom django.db.models import Q\nfrom django.shortcuts")
    o.replace(V, '''    books = Book.objects.visible_to(request.user)
    return render(request, "books/book_list.html", {"books": books})
''', '''    books = Book.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    genre = request.GET.get("genre", "")
    mood = request.GET.get("mood", "")
    if query:
        books = books.filter(Q(title__icontains=query) | Q(author__icontains=query)
                             | Q(description__icontains=query))
    if genre in dict(GENRES):
        books = books.filter(genre=genre)
    if mood in dict(MOODS):
        books = books.filter(moods__contains=mood)
    page = Paginator(books, 6).get_page(request.GET.get("page"))
    context = {"page": page, "query": query, "genre": genre, "mood": mood,
               "genres": GENRES, "moods": MOODS}
    return render(request, "books/book_list.html", context)
''')
    o.replace(V, "import Book, Reading, Suggestion\n", "import GENRES, MOODS, Book, Reading, Suggestion\n")
    o.replace(V, '''    return render(request, "books/reading_list.html", {"readings": readings})
''', '''    status = request.GET.get("status", "")
    if status in dict(Reading.STATUS):
        readings = readings.filter(status=status)
    page = Paginator(readings, 10).get_page(request.GET.get("page"))
    context = {"page": page, "status": status, "statuses": Reading.STATUS}
    return render(request, "books/reading_list.html", context)
''')
    pagination(o)
    R, H = "@T@book_list.html", "@T@reading_list.html"
    o.replace(R, '''<div class="row g-3">
  {% for book in books %}''', '''<form class="row g-2 mb-3" method="get">
  <div class="col-md"><input class="form-control" type="search" name="q" value="{{ query }}"
       placeholder="Search by title, author or story" aria-label="Search books"></div>
  <div class="col-6 col-md-auto"><select class="form-select" name="genre" aria-label="Genre">
    <option value="">All genres</option>
    {% for value, label in genres %}
    <option value="{{ value }}" {% if value == genre %}selected{% endif %}>{{ label }}</option>
    {% endfor %}
  </select></div>
  <div class="col-6 col-md-auto"><select class="form-select" name="mood" aria-label="Mood">
    <option value="">All moods</option>
    {% for value, label in moods %}
    <option value="{{ value }}" {% if value == mood %}selected{% endif %}>{{ label }}</option>
    {% endfor %}
  </select></div>
  <div class="col-md-auto"><button class="btn btn-brand w-100" type="submit">Search</button></div>
</form>

<div class="row g-3">
  {% for book in page %}''')
    o.replace(R, '''  {% endfor %}
</div>
{% endblock %}''', '''  {% endfor %}
</div>
{% include "books/_pagination.html" %}
{% endblock %}''')
    o.replace(H, '''<div class="table-responsive">''', '''<form class="d-flex gap-2 mb-3" method="get">
  <select class="form-select w-auto" name="status" aria-label="Status">
    <option value="">All books</option>
    {% for value, label in statuses %}
    <option value="{{ value }}" {% if value == status %}selected{% endif %}>{{ label }}</option>
    {% endfor %}
  </select>
  <button class="btn btn-brand" type="submit">Filter</button>
</form>
<div class="table-responsive">''')
    o.replace(H, "in readings %}", "in page %}")
    o.replace(H, "Your list is empty.", "No books here.")
    o.replace(H, '''  </table>
</div>
''', '''  </table>
</div>
{% include "books/_pagination.html" %}
''')


LESSON = K.lesson(L16,
    goal="Help readers find a book by word, genre and mood.",
    outcomes=["Search in several fields", "Combine filters", "Split a long list into pages"],
    analogy="Nobody walks along every shelf of a big library. You ask at the desk, go to the right section and read the labels. Search, filters and pages do the same work here.",
    code=[("books/views.py", 'query = request.GET', 10, "Search and filter together", ["`|` between `Q` objects means OR.", "Each filter makes the list smaller.", "Only known genres are used."]),
          ("books/views.py", "page = Paginator(books", 4, "Cut into pages", ["Each page has 6 books.", "`get_page` also handles wrong page numbers safely."]),
          PAGES_SNIP],
    open="http://127.0.0.1:8000/books/?genre=science",
    build=["Read `q`, `genre` and `mood` from `request.GET`.", "Filter with `Q` objects.", "Use `Paginator` with 6 books per page.", "Create `_pagination.html`.", "Add a status filter to the reading list."],
    expected=["Searching `doyle` shows two books", "`/books/` shows 6 books and page numbers below them", "The filters stay when you change the page"],
    mistakes=M16,
    task=["Add a search box to the books page.", "Add filters for genre and mood.", "Show 6 books on each page.", "Add a status filter to the reading list."],
    done=["?q=wells shows three books by H. G. Wells", "Search, filters and page number work together"],
    extra="Add a dropdown to sort books by title or by year.")
