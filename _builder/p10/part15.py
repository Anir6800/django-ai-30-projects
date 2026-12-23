from common import RUN
from text import K


def code(o):
    o = K.ops(o)
    M, V = "books/models.py", "books/views.py"
    o.append(M, '''

class Suggestion(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="suggestions"
    )
    moods = models.JSONField(default=list, blank=True)
    genre = models.CharField(max_length=20, choices=GENRES, blank=True)
    items = models.JSONField(default=list)
    note = models.TextField(blank=True)
    note_source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Suggestions of {self.created_at:%d %b %Y}"
''')
    o.migration("suggestion")
    o.write("books/services/suggest.py", '''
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
''')
    o.replace(V, "import Book, Reading\nfrom .services.ai import get_note\nfrom .services.recommender import recommend\n", "import Book, Reading, Suggestion\nfrom .services.suggest import make_suggestion\n")
    f = o.root / V; t = f.read_text(); i = t.index('    context = {"form": form}\n    if request.method')
    o.write(V, t[:i] + '''    if request.method == "POST" and form.is_valid():
        suggestion = make_suggestion(request.user, **form.cleaned_data)
        return redirect("suggestion_detail", pk=suggestion.pk)
    return render(request, "books/suggest.html", {"form": form})


@login_required
def suggestion_list(request):
    suggestions = request.user.suggestions.all()
    return render(request, "books/suggestion_list.html", {"suggestions": suggestions})


@login_required
def suggestion_detail(request, pk):
    suggestion = get_object_or_404(Suggestion, pk=pk, owner=request.user)
    return render(request, "books/suggestion_detail.html", {"result": suggestion})


@login_required
def suggestion_delete(request, pk):
    suggestion = get_object_or_404(Suggestion, pk=pk, owner=request.user)
    if request.method == "POST":
        suggestion.delete()
        messages.success(request, "Suggestions deleted.")
        return redirect("suggestion_list")
    return render(request, "books/confirm_delete.html", {"object": suggestion})
''')
    o.urls("suggest", 'path("history/", views.suggestion_list, name="suggestion_list")', 'path("history/<int:pk>/", views.suggestion_detail, name="suggestion_detail")', 'path("history/<int:pk>/delete/", views.suggestion_delete, name="suggestion_delete")')
    o.write("@T@suggest.html", '''
{% extends "books/base.html" %}

{% block title %}Suggestions | Book Finder{% endblock %}

{% block content %}
<div class="row justify-content-center">
  <div class="col-lg-6">
    <h1 class="h3">Suggest a book</h1>
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "books/_fields.html" %}
      <button class="btn btn-brand" type="submit">Suggest books</button>
    </form>
    <p class="mt-3">More ratings give better suggestions. <a href="{% url 'book_list' %}">Rate a book</a></p>
  </div>
</div>
{% endblock %}
''')
    o.write("@T@suggestion_detail.html", '''
{% extends "books/base.html" %}

{% block title %}Suggestions | Book Finder{% endblock %}

{% block content %}
<a href="{% url 'suggestion_list' %}">Back to history</a>
<h1 class="h3 mt-3">Books for you</h1>
<p class="text-secondary">
  {{ result.created_at|date:"d M Y, h:i A" }} | Mood: {{ result.moods|join:", "|default:"not chosen" }} |
  Genre: {{ result.get_genre_display|default:"all" }}
</p>
{% include "books/_result.html" %}
<a class="btn btn-brand btn-sm mt-3" href="{% url 'suggest' %}">Suggest again</a>
<a class="btn btn-outline-danger btn-sm mt-3" href="{% url 'suggestion_delete' result.pk %}">Delete</a>
{% endblock %}
''')
    o.write("@T@suggestion_list.html", '''
{% extends "books/base.html" %}

{% block title %}History | Book Finder{% endblock %}

{% block content %}
<h1 class="h3">My suggestions</h1>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Date</th><th>Mood</th><th>Best book</th><th>Score</th><th></th></tr></thead>
    <tbody>
      {% for suggestion in suggestions %}
      <tr>
        <td>{{ suggestion.created_at|date:"d M Y" }}</td>
        <td>{{ suggestion.moods|join:", "|default:"Not chosen" }}</td>
        <td>{{ suggestion.items.0.title|default:"No match" }}</td>
        <td><strong>{{ suggestion.items.0.score|default:0 }}%</strong></td>
        <td><a href="{% url 'suggestion_detail' suggestion.pk %}">Open</a></td>
      </tr>
      {% empty %}
      <tr><td colspan="5">No suggestions yet. <a href="{% url 'suggest' %}">Get your first one</a></td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>
{% endblock %}
''')
    o.nav("My reading", "suggestion_list", "History")
    o.replace("books/admin.py", "import Book, Reading\n", "import Book, Reading, Suggestion\n")
    o.append("books/admin.py", '''

@admin.register(Suggestion)
class SuggestionAdmin(admin.ModelAdmin):
    list_display = ["owner", "moods", "genre", "note_source", "created_at"]
''')


LESSON = K.lesson(
    title="Save suggestions and show history",
    goal="Save every list of suggestions, so readers can come back when they want a new book.",
    outcomes=["Save lists with JSONField", "Move shared logic to a service", "Build a history page"],
    analogy="A friend tells you five good books. If you do not write them down, you forget four. Our history page is the paper where the names are written.",
    concepts=[("JSONField", "One column that can keep a Python list with titles, scores and reasons."),
              ("Service function", "One function that does the full job, used by pages and later by the API."),
              ("Snapshot", "The saved list shows your taste on that day. It does not change later.")],
    code=[("books/services/suggest.py", "def make_suggestion", 13, "One function for the full job", ["Read the books and ratings, recommend, explain, save.", "Only books that the user may see are used."]),
          ("books/views.py", "def suggest", 6, "A very short view", ["All the work is in the service.", "Redirect to the saved result."]),
          ("books/views.py", "def suggestion_detail", 3, "Open one result", ["Only the owner can open it.", "Other users get a 404 page."])],
    run=RUN, open="http://127.0.0.1:8000/suggest/",
    build=["Create the `Suggestion` model and migrate.", "Write `services/suggest.py`.", "Make the `suggest` view save and redirect.", "Add list, detail and delete pages.", "Add History to the menu."],
    expected=["After Suggest books you go to a saved result page", "History lists every result with its best book", "Results are still there after you log in again"],
    mistakes=[("`no such table: books_suggestion`", "Run `makemigrations` and `migrate`."),
              ("Results of all users are visible", "Use `request.user.suggestions`, not `Suggestion.objects.all()`."),
              ("`Object of type set is not JSON serializable`", "JSONField needs lists. Use `list(...)` before saving.")],
    task=["Create a Suggestion model that stores the list and the note.", "Save every result automatically.", "Create a history page and a result page.", "Allow the owner to delete a result."],
    done=["Two results appear in the history", "Another user cannot open your result"],
    extra="Add an Add to my list button beside each suggested book.",
    quiz=[("What can a JSONField store?", "Lists, dictionaries, numbers and text."),
          ("Why redirect after saving?", "So a page refresh does not make a second result."),
          ("Why is the logic in a service and not in the view?", "So the API can use the same function.")])
