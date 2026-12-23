from common import RUN
from text import K


def code(o):
    o = K.ops(o)
    V, F = "movies/views.py", "movies/forms.py"
    o.write("movies/services/__init__.py", "")
    o.write("movies/services/picker.py", '''
"""Gives every film a score for the user's wishes. No AI needed."""

# The biggest number of points for each wish.
MOOD_POINTS, GENRE_POINTS, LANGUAGE_POINTS, TIME_POINTS = 40, 25, 20, 15


def score_movie(movie, moods=(), genre="", language="", max_minutes=None):
    """Returns (score from 0 to 100, list of reasons)."""
    points, possible, reasons = 0, 0, []
    if moods:
        possible += MOOD_POINTS
        shared = [mood for mood in moods if mood in movie.mood_list()]
        points += MOOD_POINTS * len(shared) / len(moods)
        if shared:
            reasons.append(f"Fits your mood: {', '.join(shared)}")
    if genre:
        possible += GENRE_POINTS
        if movie.genre == genre:
            points += GENRE_POINTS
            reasons.append(f"{movie.get_genre_display()}, as you asked")
    if language:
        possible += LANGUAGE_POINTS
        if movie.language == language:
            points += LANGUAGE_POINTS
            reasons.append(f"In {movie.get_language_display()}")
    if max_minutes:
        possible += TIME_POINTS
        if movie.minutes <= max_minutes:
            points += TIME_POINTS
            reasons.append(f"{movie.minutes} minutes, inside your limit of {max_minutes}")
    return (round(100 * points / possible) if possible else 0), reasons


def pick_movies(movies, wishes, watched_ids=(), limit=6):
    """The best films first. Films that the user has watched are left out."""
    results = []
    for movie in movies:
        if movie.pk in watched_ids:
            continue
        score, reasons = score_movie(movie, **wishes)
        if score:
            results.append({
                "id": movie.pk, "title": movie.title, "year": movie.year,
                "genre": movie.get_genre_display(), "language": movie.get_language_display(),
                "minutes": movie.minutes, "score": score, "reasons": reasons,
            })
    results.sort(key=lambda item: (-item["score"], item["title"]))
    return results[:limit]
''')
    o.append(F, '''

class PickForm(BootstrapMixin, forms.Form):
    TIMES = [("", "Any length"), (100, "Up to 100 minutes"),
             (120, "Up to 2 hours"), (150, "Up to 2.5 hours")]

    moods = forms.MultipleChoiceField(
        choices=MOODS, required=False, widget=forms.CheckboxSelectMultiple,
        label="What kind of film do you want?",
    )
    genre = forms.ChoiceField(choices=[("", "Any genre")] + GENRES, required=False)
    language = forms.ChoiceField(choices=[("", "Any language")] + LANGUAGES, required=False)
    max_minutes = forms.TypedChoiceField(
        choices=TIMES, coerce=int, empty_value=None, required=False, label="Your free time",
    )

    def clean(self):
        data = super().clean()
        if not self.errors and not any(data.values()):
            raise forms.ValidationError("Choose a mood, genre, language or time first.")
        return data
''')
    o.replace(F, "import MOODS, Movie, WatchItem\n", "import GENRES, LANGUAGES, MOODS, Movie, WatchItem\n")
    o.replace(V, "import MovieForm, SignUpForm, WatchForm\nfrom .models import Movie, WatchItem\n", "import MovieForm, PickForm, SignUpForm, WatchForm\nfrom .models import Movie, WatchItem\nfrom .services.picker import pick_movies\n")
    o.append(V, '''

@login_required
def pick(request):
    form = PickForm(request.POST or None)
    context = {"form": form}
    if request.method == "POST" and form.is_valid():
        movies = Movie.objects.visible_to(request.user)
        watched = request.user.watchlist.filter(status="watched")
        watched_ids = set(watched.values_list("movie_id", flat=True))
        items = pick_movies(movies, form.cleaned_data, watched_ids)
        context["result"] = {"items": items}
    return render(request, "movies/pick.html", context)
''')
    o.urls("watch_delete", 'path("pick/", views.pick, name="pick")')
    o.write("@T@pick.html", '''
{% extends "movies/base.html" %}

{% block title %}Pick a film | Movie Mood{% endblock %}

{% block content %}
<div class="row g-4">
  <div class="col-lg-4">
    <h1 class="h3">Pick a film</h1>
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "movies/_fields.html" %}
      <button class="btn btn-brand" type="submit">Find films</button>
    </form>
  </div>
  <div class="col-lg-8">
    {% if result %}
      {% include "movies/_result.html" %}
    {% else %}
      <p class="text-secondary mt-lg-5">Choose your mood. Your films will appear here.</p>
    {% endif %}
  </div>
</div>
{% endblock %}
''')
    o.write("@T@_result.html", '''
{% for item in result.items %}
<div class="card card-body mb-2 py-2">
  <div class="d-flex justify-content-between align-items-center">
    <span><a class="fw-semibold" href="{% url 'movie_detail' item.id %}">{{ item.title }}</a>
      <small class="text-secondary d-block">
        {{ item.genre }} | {{ item.language }} | {{ item.minutes }} min
      </small></span>
    <strong class="score fs-5">{{ item.score }}%</strong>
  </div>
  <div class="progress my-1" style="height: 6px" role="progressbar" aria-label="Score"
       aria-valuenow="{{ item.score }}" aria-valuemin="0" aria-valuemax="100">
    <div class="progress-bar" style="width: {{ item.score }}%; background: var(--brand)"></div>
  </div>
  <ul class="small mb-0">{% for reason in item.reasons %}<li>{{ reason }}</li>{% endfor %}</ul>
</div>
{% empty %}
<div class="alert alert-info">No film fits. Choose another mood, genre or language.</div>
{% endfor %}
''')
    o.nav("Watchlist", "pick", "Pick a film")
    o.replace("@T@home.html", '''href="{% url 'movie_list' %}">Browse films''', '''href="{% url 'pick' %}">Pick a film''')


LESSON = K.lesson(
    title="Main logic: score the films",
    goal="Compare every film with the user's wishes, give it a score and explain the reasons.",
    outcomes=["Give each wish a weight", "Turn points into a percentage", "Write a reason for every point"],
    analogy="You ask a friend for a film: funny, in Hindi, not too long. She thinks about each wish and says: this one fits all three, that one fits two. Our program counts in the same way.",
    concepts=[("Weight", "Mood counts 40 points, genre 25, language 20 and time 15."),
              ("Possible points", "We count only the wishes that the user really chose."),
              ("Explainable", "Every point has a reason that a person can check.")],
    code=[("movies/services/picker.py", "    points, possible, reasons", 12, "Mood and genre points", ["Two moods chosen and one found gives half of the 40 points.", "`possible` grows only for chosen wishes."]),
          ("movies/services/picker.py", "    if max_minutes:", 6, "Time and the final score", ["A film inside the limit gets all 15 points.", "Without any wish the score is 0, so we never divide by zero."]),
          ("movies/services/picker.py", "    for movie in movies:", 5, "Leave out watched films", ["Watched films are never picked again.", "Films with 0 points are not shown."])],
    run=RUN, open="http://127.0.0.1:8000/pick/",
    build=["Write `score_movie` in `services/picker.py`.", "Add `pick_movies`.", "Create `PickForm` with moods, genre, language and time.", "Write the `pick` view and URL.", "Create `pick.html` and `_result.html`.", "Test: Funny and Relaxing, Comedy, Hindi, up to 2 hours."],
    expected=["The best film comes first with its percentage", "Every film shows one or more reasons", "Watched films are not in the list"],
    mistakes=[("`division by zero`", "The user chose nothing. Check `possible` before you divide."),
              ("`'<=' not supported between int and str`", "Use `TypedChoiceField` with `coerce=int`, so 120 is a number."),
              ("A watched film comes again", "Collect the ids of watched films and skip them.")],
    task=["Give points for mood, genre, language and time.", "Change the points to a score from 0 to 100.", "Write a reason for each point.", "Sort by score and show the best six."],
    done=["The Umbrella Inspector gets 100% for the test in step 6", "A film marked as watched disappears from the results"],
    extra="Give 7 points to films that are at most 10 minutes too long.",
    quiz=[("A user chooses only a mood. What is the biggest number of points?", "40, and 40 of 40 is shown as 100%."),
          ("Why do we show reasons?", "So the user can understand and trust the result."),
          ("Why do we not remove films with another language?", "They can still fit the mood. They only get a lower score.")])
