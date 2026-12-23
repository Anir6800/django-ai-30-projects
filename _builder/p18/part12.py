from common import RUN
from text import K


def code(o):
    o = K.ops(o)
    M, V, F = "movies/models.py", "movies/views.py", "movies/forms.py"
    o.append(M, '''

class WatchItem(models.Model):
    """One film on one user's watchlist."""
    STATUS = [("want", "Want to watch"), ("watched", "Watched")]
    RATINGS = [(5, "5 - Loved it"), (4, "4 - Good"), (3, "3 - Okay"), (2, "2 - Weak"), (1, "1 - Bad")]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="watchlist"
    )
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="watch_items")
    status = models.CharField(max_length=10, choices=STATUS, default="want")
    rating = models.PositiveSmallIntegerField(choices=RATINGS, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["owner", "movie"], name="one_row_per_movie"),
        ]

    def __str__(self):
        return f"{self.movie}: {self.get_status_display()}"
''')
    o.migration("watchitem")
    o.replace(F, "import MOODS, Movie\n", "import MOODS, Movie, WatchItem\n")
    o.append(F, '''

class WatchForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = WatchItem
        fields = ["status", "rating"]

    def clean(self):
        data = super().clean()
        if data.get("rating") and data.get("status") != "watched":
            raise forms.ValidationError("You can rate a film only after you watch it.")
        return data
''')
    o.replace(V, "import MovieForm, SignUpForm\nfrom .models import Movie\n", "import MovieForm, SignUpForm, WatchForm\nfrom .models import Movie, WatchItem\n")
    o.replace(V, '''    return render(request, "movies/movie_detail.html", {"movie": movie})
''', '''    context = {"movie": movie}
    if request.user.is_authenticated:
        item = WatchItem.objects.filter(owner=request.user, movie=movie).first()
        context["form"] = WatchForm(instance=item)
    return render(request, "movies/movie_detail.html", context)
''')
    o.append(V, '''

@login_required
def watchlist(request):
    items = request.user.watchlist.select_related("movie")
    return render(request, "movies/watchlist.html", {"items": items})


@login_required
def watch_save(request, pk):
    movie = get_object_or_404(Movie.objects.visible_to(request.user), pk=pk)
    item = WatchItem.objects.filter(owner=request.user, movie=movie).first()
    item = item or WatchItem(owner=request.user, movie=movie)
    form = WatchForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your watchlist is updated.")
        return redirect("watchlist")
    return render(request, "movies/form.html", {"form": form, "heading": movie.title})


@login_required
def watch_delete(request, pk):
    item = get_object_or_404(WatchItem, pk=pk, owner=request.user)
    if request.method == "POST":
        item.delete()
        messages.success(request, "Removed from your watchlist.")
        return redirect("watchlist")
    return render(request, "movies/confirm_delete.html", {"object": item})
''')
    o.urls("movie_delete", 'path("movies/<int:pk>/watch/", views.watch_save, name="watch_save")', 'path("watchlist/", views.watchlist, name="watchlist")', 'path("watchlist/<int:pk>/delete/", views.watch_delete, name="watch_delete")')
    o.replace("@T@movie_detail.html", '''  </div>
</div>
{% endblock %}''', '''  </div>
</div>
{% if form %}
<form method="post" action="{% url 'watch_save' movie.pk %}" class="card card-body mt-3">
  {% csrf_token %}
  <h2 class="h5">My watchlist</h2>
  <div class="row g-2 align-items-end">
    <div class="col-md-4"><label class="form-label" for="id_status">Status</label>{{ form.status }}</div>
    <div class="col-md-4"><label class="form-label" for="id_rating">Rating (after you watch)</label>{{ form.rating }}</div>
    <div class="col-md-4"><button class="btn btn-brand w-100" type="submit">Save to my list</button></div>
  </div>
</form>
{% endif %}
{% endblock %}''')
    o.write("@T@watchlist.html", '''
{% extends "movies/base.html" %}

{% block title %}Watchlist | Movie Mood{% endblock %}

{% block content %}
<h1 class="h3">My watchlist</h1>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Film</th><th>Status</th><th>Rating</th><th></th></tr></thead>
    <tbody>
      {% for item in items %}
      <tr>
        <td><a href="{% url 'movie_detail' item.movie.pk %}">{{ item.movie.title }}</a><br>
          <small class="text-secondary">{{ item.movie.get_language_display }} | {{ item.movie.minutes }} min</small></td>
        <td>{{ item.get_status_display }}</td>
        <td>{{ item.get_rating_display|default:"Not rated" }}</td>
        <td><a class="text-danger" href="{% url 'watch_delete' item.pk %}">Remove</a></td>
      </tr>
      {% empty %}
      <tr><td colspan="4">Your list is empty. <a href="{% url 'movie_list' %}">Choose a film</a></td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>
{% endblock %}
''')
    o.nav("About", "watchlist", "Watchlist", only_users=True)
    o.replace("movies/admin.py", "import Movie\n", "import Movie, WatchItem\n")
    o.append("movies/admin.py", '''

@admin.register(WatchItem)
class WatchItemAdmin(admin.ModelAdmin):
    list_display = ["movie", "owner", "status", "rating"]
''')


LESSON = K.lesson(
    title="Watchlist and ratings",
    goal="Let users save films for later, mark them as watched and give stars.",
    outcomes=["Connect users and films with a middle table", "Allow only one row per user and film", "Check two form fields together"],
    analogy="Your friends tell you about good films, and you write them on a page. After you watch one, you tick it and add stars. The WatchItem table is that page, one for every user.",
    concepts=[("Middle table", "Connects two tables. One user has many films, and one film has many users."),
              ("UniqueConstraint", "The database refuses a second row for the same user and film."),
              ("clean()", "Checks fields that depend on each other, such as status and rating.")],
    code=[("movies/models.py", "constraints = [", 3, "One row for each user and film", ["The database itself checks this rule.", "Even a mistake in a view cannot break it."]),
          ("movies/forms.py", "class WatchForm", 10, "A rule for two fields", ["`clean()` runs after the single fields are checked.", "A rating needs the status watched."]),
          ("movies/views.py", "def watch_save", 10, "Change or create", ["`first()` gives the old row or None.", "The owner is always the logged-in user."])],
    run=RUN, open="http://127.0.0.1:8000/movies/1/",
    build=["Create the `WatchItem` model and migrate.", "Write `WatchForm` with a `clean` method.", "Write the list, save and delete views and their URLs.", "Add the form to the film page.", "Create `watchlist.html`.", "Add Watchlist to the menu."],
    expected=["Every film page has a status and a rating", "Watchlist shows your films and stars", "Rating a film that is not watched shows an error"],
    mistakes=[("`UNIQUE constraint failed`", "Find the old row first and change it. Do not always create a new one."),
              ("The rating is lost", "Pass `instance=item` to the form."),
              ("`KeyError: 'rating'`", "In `clean()` use `data.get`, because a wrong field is missing.")],
    task=["Create a WatchItem model with user, film, status and rating.", "Allow only one row for each user and film.", "Accept a rating only for watched films.", "Show the user's own watchlist."],
    done=["Saving the same film twice changes the old row", "Another user sees only their own list"],
    extra="Add a short private note to each film on the list.",
    quiz=[("Why do we need a table between User and Movie?", "One user has many films and one film has many users."),
          ("What does UniqueConstraint do?", "It stops a second row for the same user and film."),
          ("When do we use clean() and not clean_rating()?", "When the rule needs two or more fields.")])
