from common import L16, M16, PAGES_SNIP, pagination
from text import K


def code(o):
    o = K.ops(o)
    V = "movies/views.py"
    o.replace(V, "from django.shortcuts", "from django.core.paginator import Paginator\nfrom django.db.models import Q\nfrom django.shortcuts")
    o.replace(V, '''    movies = Movie.objects.visible_to(request.user)
    return render(request, "movies/movie_list.html", {"movies": movies})
''', '''    movies = Movie.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    genre = request.GET.get("genre", "")
    language = request.GET.get("language", "")
    mood = request.GET.get("mood", "")
    if query:
        movies = movies.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if genre in dict(GENRES):
        movies = movies.filter(genre=genre)
    if language in dict(LANGUAGES):
        movies = movies.filter(language=language)
    if mood in dict(MOODS):
        movies = movies.filter(moods__contains=mood)
    page = Paginator(movies, 6).get_page(request.GET.get("page"))
    filters = [
        ("genre", "All genres", GENRES, genre),
        ("language", "All languages", LANGUAGES, language),
        ("mood", "All moods", MOODS, mood),
    ]
    context = {"page": page, "query": query, "filters": filters}
    return render(request, "movies/movie_list.html", context)
''')
    o.replace(V, "import Movie, Pick, WatchItem\n", "import GENRES, LANGUAGES, MOODS, Movie, Pick, WatchItem\n")
    o.replace(V, '''    return render(request, "movies/watchlist.html", {"items": items})
''', '''    status = request.GET.get("status", "")
    if status in dict(WatchItem.STATUS):
        items = items.filter(status=status)
    page = Paginator(items, 10).get_page(request.GET.get("page"))
    context = {"page": page, "status": status, "statuses": WatchItem.STATUS}
    return render(request, "movies/watchlist.html", context)
''')
    pagination(o)
    R, H = "@T@movie_list.html", "@T@watchlist.html"
    o.replace(R, '''<div class="row g-3">
  {% for movie in movies %}''', '''<form class="row g-2 mb-3" method="get">
  <div class="col-lg"><input class="form-control" type="search" name="q" value="{{ query }}"
       placeholder="Search by title or story" aria-label="Search films"></div>
  {% for name, all_label, choices, chosen in filters %}
  <div class="col-sm-4 col-lg-auto"><select class="form-select" name="{{ name }}" aria-label="{{ name|title }}">
    <option value="">{{ all_label }}</option>
    {% for value, label in choices %}
    <option value="{{ value }}" {% if value == chosen %}selected{% endif %}>{{ label }}</option>
    {% endfor %}
  </select></div>
  {% endfor %}
  <div class="col-lg-auto"><button class="btn btn-brand w-100" type="submit">Search</button></div>
</form>

<div class="row g-3">
  {% for movie in page %}''')
    o.replace(R, '''  {% endfor %}
</div>
{% endblock %}''', '''  {% endfor %}
</div>
{% include "movies/_pagination.html" %}
{% endblock %}''')
    o.replace(H, '''<div class="table-responsive">''', '''<form class="d-flex gap-2 mb-3" method="get">
  <select class="form-select w-auto" name="status" aria-label="Status">
    <option value="">All films</option>
    {% for value, label in statuses %}
    <option value="{{ value }}" {% if value == status %}selected{% endif %}>{{ label }}</option>
    {% endfor %}
  </select>
  <button class="btn btn-brand" type="submit">Filter</button>
</form>
<div class="table-responsive">''')
    o.replace(H, "in items %}", "in page %}")
    o.replace(H, "Your list is empty.", "No films here.")
    o.replace(H, '''  </table>
</div>
''', '''  </table>
</div>
{% include "movies/_pagination.html" %}
''')


LESSON = K.lesson(L16,
    goal="Help users find a film by word, genre, language and mood.",
    outcomes=["Search in several fields", "Combine filters", "Split a long list into pages"],
    analogy="A ticket website has hundreds of films. You choose your language, then a type, and only a few posters stay. Our filters do the same work.",
    code=[("movies/views.py", "    if query:", 8, "Search and filter together", ["`|` between `Q` objects means OR.", "Each filter makes the list smaller.", "Only known words are used."]),
          ("movies/views.py", "    page = Paginator(movies", 6, "Pages and dropdowns", ["Each page has 6 films.", "One list describes all three dropdowns, so the HTML is written only once."]),
          PAGES_SNIP],
    open="http://127.0.0.1:8000/movies/?language=ta",
    build=["Read `q`, `genre`, `language` and `mood` from `request.GET`.", "Filter with `Q` objects.", "Use `Paginator` with 6 films per page.", "Create `_pagination.html`.", "Add a status filter to the watchlist."],
    expected=["Searching `kolkata` shows Tramline Serenade", "`/movies/` shows 6 films and page numbers below them", "The filters stay when you change the page"],
    mistakes=M16[:2] + [("The list is empty after the change", "Loop over `page`, not `movies`.")],
    task=["Add a search box to the films page.", "Add filters for genre, language and mood.", "Show 6 films on each page.", "Add a status filter to the watchlist."],
    done=["?language=ta shows four Tamil films", "Search, filters and page number work together"],
    extra="Add a dropdown to sort films by title or by length.")
