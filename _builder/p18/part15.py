from common import RUN
from text import K


def code(o):
    o = K.ops(o)
    M, V = "movies/models.py", "movies/views.py"
    o.append(M, '''

class Pick(models.Model):
    """The wishes of a user and the films that the app found."""
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="picks"
    )
    moods = models.JSONField(default=list, blank=True)
    genre = models.CharField(max_length=20, choices=GENRES, blank=True)
    language = models.CharField(max_length=2, choices=LANGUAGES, blank=True)
    max_minutes = models.PositiveSmallIntegerField(null=True, blank=True)
    items = models.JSONField(default=list)
    source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Films of {self.created_at:%d %b %Y}"
''')
    o.migration("pick")
    o.write("movies/services/make_pick.py", '''
"""Does the full job: find films, score them and save the result."""
from movies.models import Movie, Pick

from .picker import pick_movies
from .tmdb import get_movies


def make_pick(user, **wishes):
    movies, source = get_movies(Movie.objects.visible_to(user), wishes)
    watched = user.watchlist.filter(status="watched")
    watched_ids = set(watched.values_list("movie_id", flat=True))
    items = pick_movies(movies, wishes, watched_ids)
    return Pick.objects.create(owner=user, items=items, source=source, **wishes)
''')
    o.replace(V, "import Movie, WatchItem\nfrom .services.picker import pick_movies\nfrom .services.tmdb import get_movies\n", "import Movie, Pick, WatchItem\nfrom .services.make_pick import make_pick\n")
    f = o.root / V; t = f.read_text(); i = t.index('    context = {"form": form}\n    if request.method')
    o.write(V, t[:i] + '''    if request.method == "POST" and form.is_valid():
        result = make_pick(request.user, **form.cleaned_data)
        return redirect("pick_detail", pk=result.pk)
    return render(request, "movies/pick.html", {"form": form})


@login_required
def pick_list(request):
    return render(request, "movies/pick_list.html", {"picks": request.user.picks.all()})


@login_required
def pick_detail(request, pk):
    result = get_object_or_404(Pick, pk=pk, owner=request.user)
    return render(request, "movies/pick_detail.html", {"result": result})


@login_required
def pick_delete(request, pk):
    result = get_object_or_404(Pick, pk=pk, owner=request.user)
    if request.method == "POST":
        result.delete()
        messages.success(request, "Result deleted.")
        return redirect("pick_list")
    return render(request, "movies/confirm_delete.html", {"object": result})
''')
    o.urls("pick", 'path("history/", views.pick_list, name="pick_list")', 'path("history/<int:pk>/", views.pick_detail, name="pick_detail")', 'path("history/<int:pk>/delete/", views.pick_delete, name="pick_delete")')
    o.write("@T@pick.html", '''
{% extends "movies/base.html" %}

{% block title %}Pick a film | Movie Mood{% endblock %}

{% block content %}
<div class="row justify-content-center">
  <div class="col-lg-6">
    <h1 class="h3">Pick a film</h1>
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "movies/_fields.html" %}
      <button class="btn btn-brand" type="submit">Find films</button>
    </form>
  </div>
</div>
{% endblock %}
''')
    o.write("@T@pick_detail.html", '''
{% extends "movies/base.html" %}

{% block title %}Films for you | Movie Mood{% endblock %}

{% block content %}
<a href="{% url 'pick_list' %}">Back to history</a>
<h1 class="h3 mt-3">Films for you</h1>
<p class="text-secondary">
  {{ result.created_at|date:"d M Y, h:i A" }} | Mood: {{ result.moods|join:", "|default:"any" }} |
  Genre: {{ result.get_genre_display|default:"any" }} | Language: {{ result.get_language_display|default:"any" }} |
  Time: {% if result.max_minutes %}up to {{ result.max_minutes }} min{% else %}any{% endif %}
</p>
{% include "movies/_result.html" %}
<a class="btn btn-brand btn-sm mt-3" href="{% url 'pick' %}">Pick again</a>
<a class="btn btn-outline-danger btn-sm mt-3" href="{% url 'pick_delete' result.pk %}">Delete</a>
{% endblock %}
''')
    o.write("@T@pick_list.html", '''
{% extends "movies/base.html" %}

{% block title %}History | Movie Mood{% endblock %}

{% block content %}
<h1 class="h3">My results</h1>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Date</th><th>Mood</th><th>Best film</th><th>Score</th><th></th></tr></thead>
    <tbody>
      {% for pick in picks %}
      <tr>
        <td>{{ pick.created_at|date:"d M Y" }}</td>
        <td>{{ pick.moods|join:", "|default:"Any" }}</td>
        <td>{{ pick.items.0.title|default:"No match" }}</td>
        <td><strong>{{ pick.items.0.score|default:0 }}%</strong></td>
        <td><a href="{% url 'pick_detail' pick.pk %}">Open</a></td>
      </tr>
      {% empty %}
      <tr><td colspan="5">No results yet. <a href="{% url 'pick' %}">Pick your first film</a></td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>
{% endblock %}
''')
    o.nav("Watchlist", "pick_list", "History")
    o.replace("movies/admin.py", "import Movie, WatchItem\n", "import Movie, Pick, WatchItem\n")
    o.append("movies/admin.py", '''

@admin.register(Pick)
class PickAdmin(admin.ModelAdmin):
    list_display = ["owner", "moods", "genre", "language", "source", "created_at"]
''')


LESSON = K.lesson(
    title="Save results and show history",
    goal="Save every list of films, so users can come back to it on another evening.",
    outcomes=["Save lists with JSONField", "Move shared logic to a service", "Build a history page"],
    analogy="A friend tells you six good films. If you do not write them down, you forget five. Our history page is the paper where the names are written.",
    concepts=[("JSONField", "One column that can keep a Python list with titles, scores and reasons."),
              ("Service function", "One function that does the full job, used by pages and later by the API."),
              ("Snapshot", "The saved list shows the result of that day. It does not change later.")],
    code=[("movies/services/make_pick.py", "def make_pick", 6, "One function for the full job", ["Find films, leave out watched ones, score and save.", "`**wishes` carries moods, genre, language and time together."]),
          ("movies/views.py", "def pick(request", 6, "A very short view", ["All the work is in the service.", "Redirect to the saved result."]),
          ("movies/views.py", "def pick_detail", 3, "Open one result", ["Only the owner can open it.", "Other users get a 404 page."])],
    run=RUN, open="http://127.0.0.1:8000/pick/",
    build=["Create the `Pick` model and migrate.", "Write `services/make_pick.py`.", "Make the `pick` view save and redirect.", "Add list, detail and delete pages.", "Add History to the menu."],
    expected=["After Find films you go to a saved result page", "History lists every result with its best film", "Results are still there after you log in again"],
    mistakes=[("`no such table: movies_pick`", "Run `makemigrations` and `migrate`."),
              ("Results of all users are visible", "Use `request.user.picks`, not `Pick.objects.all()`."),
              ("An old link opens a 404 page", "The film was deleted later. The saved list keeps its name.")],
    task=["Create a Pick model that stores the wishes and the films.", "Save every result automatically.", "Create a history page and a result page.", "Allow the owner to delete a result."],
    done=["Two results appear in the history", "Another user cannot open your result"],
    extra="Add an Add to watchlist button beside each sample film.",
    quiz=[("What can a JSONField store?", "Lists, dictionaries, numbers and text."),
          ("Why redirect after saving?", "So a page refresh does not make a second result."),
          ("Why is the logic in a service and not in the view?", "So the API can use the same function.")])
