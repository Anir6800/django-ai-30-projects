from common import RUN
from text import K


def code(o):
    o = K.ops(o)
    V, F = "books/views.py", "books/forms.py"
    o.write("books/services/__init__.py", "")
    o.write("books/services/recommender.py", '''
"""Suggests books from your ratings and your mood today. No AI needed."""
from collections import Counter

# The biggest number of points for each part.
GENRE_POINTS, TASTE_POINTS, MOOD_POINTS = 40, 30, 30


def learn_taste(readings):
    """5 stars give +2, 4 stars +1, 3 stars 0, 2 stars -1 and 1 star -2."""
    genres, moods = Counter(), Counter()
    for reading in readings:
        if reading.rating:
            genres[reading.book.genre] += reading.rating - 3
            for mood in reading.book.mood_list():
                moods[mood] += reading.rating - 3
    return genres, moods


def share(value, counter):
    """How strong is this like compared with the strongest like? From 0 to 1."""
    best = max(counter.values(), default=0)
    return max(value, 0) / best if best > 0 else 0


def score_book(book, genres, moods, today):
    book_moods = book.mood_list()
    average = sum(moods[mood] for mood in book_moods) / max(len(book_moods), 1)
    points = GENRE_POINTS * share(genres[book.genre], genres)
    points += TASTE_POINTS * share(average, moods)
    possible = GENRE_POINTS + TASTE_POINTS if max(genres.values(), default=0) > 0 else 0
    if today:
        points += MOOD_POINTS * len(set(today) & set(book_moods)) / len(today)
        possible += MOOD_POINTS
    return round(100 * points / possible) if possible else 0


def find_reasons(book, liked, today):
    reasons = []
    same_genre = [r.book.title for r in liked if r.book.genre == book.genre]
    if same_genre:
        reasons.append(f"You liked {same_genre[0]}, also {book.get_genre_display().lower()}")
    book_moods = set(book.mood_list())
    for reading in liked:
        shared = [m for m in reading.book.mood_list() if m in book_moods]
        if shared and reading.book.title not in same_genre:
            reasons.append(f"{' and '.join(shared).capitalize()} like {reading.book.title}")
            break
    now = [mood for mood in today if mood in book_moods]
    if now:
        reasons.append(f"Fits your mood today: {', '.join(now)}")
    return reasons


def recommend(books, readings, today=(), limit=6):
    readings = list(readings)
    genres, moods = learn_taste(readings)
    liked = sorted((r for r in readings if (r.rating or 0) >= 4), key=lambda r: -r.rating)
    known = {reading.book_id for reading in readings}
    results = []
    for book in books:
        if book.pk in known:
            continue  # it is already on the user's list
        score = score_book(book, genres, moods, today)
        reasons = find_reasons(book, liked, today)
        if score and reasons:
            results.append({
                "id": book.pk, "title": book.title, "author": book.author,
                "genre": book.get_genre_display(), "score": score, "reasons": reasons,
            })
    results.sort(key=lambda r: (-r["score"], r["title"]))
    return results[:limit]
''')
    o.append(F, '''

class RecommendForm(BootstrapMixin, forms.Form):
    moods = forms.MultipleChoiceField(
        choices=MOODS, required=False, widget=forms.CheckboxSelectMultiple,
        label="What is your mood today?",
    )
    genre = forms.ChoiceField(
        choices=[("", "All genres")] + GENRES, required=False, label="Only this genre"
    )

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean(self):
        data = super().clean()
        has_liked = self.user.readings.filter(rating__gte=4).exists()
        if not data.get("moods") and not has_liked:
            raise forms.ValidationError("Choose a mood, or rate a book with 4 or 5 stars first.")
        return data
''')
    o.replace(F, "import MOODS, Book, Reading\n", "import GENRES, MOODS, Book, Reading\n")
    o.replace(V, "import BookForm, ReadingForm, SignUpForm\nfrom .models import Book, Reading\n", "import BookForm, ReadingForm, RecommendForm, SignUpForm\nfrom .models import Book, Reading\nfrom .services.recommender import recommend\n")
    o.append(V, '''

@login_required
def suggest(request):
    form = RecommendForm(request.POST or None, user=request.user)
    context = {"form": form}
    if request.method == "POST" and form.is_valid():
        books = Book.objects.visible_to(request.user)
        if form.cleaned_data["genre"]:
            books = books.filter(genre=form.cleaned_data["genre"])
        readings = request.user.readings.select_related("book")
        context["result"] = {"items": recommend(books, readings, form.cleaned_data["moods"])}
    return render(request, "books/suggest.html", context)
''')
    o.urls("reading_delete", 'path("suggest/", views.suggest, name="suggest")')
    o.write("@T@suggest.html", '''
{% extends "books/base.html" %}

{% block title %}Suggestions | Book Finder{% endblock %}

{% block content %}
<div class="row g-4">
  <div class="col-lg-4">
    <h1 class="h3">Suggest a book</h1>
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "books/_fields.html" %}
      <button class="btn btn-brand" type="submit">Suggest books</button>
    </form>
    <p class="mt-3">More ratings give better suggestions. <a href="{% url 'book_list' %}">Rate a book</a></p>
  </div>
  <div class="col-lg-8">
    {% if result %}
      {% include "books/_result.html" %}
    {% else %}
      <p class="text-secondary mt-lg-5">Choose your mood. Your suggestions will appear here.</p>
    {% endif %}
  </div>
</div>
{% endblock %}
''')
    o.write("@T@_result.html", '''
{% for item in result.items %}
<div class="card card-body mb-2 py-2">
  <div class="d-flex justify-content-between align-items-center">
    <span><a class="fw-semibold" href="{% url 'book_detail' item.id %}">{{ item.title }}</a>
      <small class="text-secondary d-block">{{ item.author }} | {{ item.genre }}</small></span>
    <strong class="score fs-5">{{ item.score }}%</strong>
  </div>
  <div class="progress my-1" style="height: 6px" role="progressbar" aria-label="Score"
       aria-valuenow="{{ item.score }}" aria-valuemin="0" aria-valuemax="100">
    <div class="progress-bar" style="width: {{ item.score }}%; background: var(--brand)"></div>
  </div>
  <ul class="small mb-0">{% for reason in item.reasons %}<li>{{ reason }}</li>{% endfor %}</ul>
</div>
{% empty %}
<div class="alert alert-info">No new book fits. Choose another mood or genre, or rate more books.</div>
{% endfor %}
''')
    o.nav("My reading", "suggest", "Suggest")
    o.replace("@T@home.html", '''href="{% url 'book_list' %}">Browse books''', '''href="{% url 'suggest' %}">Suggest a book''')


LESSON = K.lesson(
    title="Main logic: recommend books",
    goal="Learn the user's taste from ratings, give every new book a score and explain the reasons.",
    outcomes=["Turn stars into plus and minus points", "Combine three scores into one percentage", "Write a reason for every suggestion"],
    analogy="A good bookshop owner remembers you. You loved two detective stories and did not finish the sad one. So he shows you another detective story and says why.",
    concepts=[("Content-based", "We compare the books themselves: genre and moods. We do not need other users."),
              ("Weight", "Genre counts 40 points, your usual moods 30, your mood today 30."),
              ("Explainable", "Every score has a reason that a person can check.")],
    code=[("books/services/recommender.py", "def learn_taste", 9, "Stars become points", ["Good books add points to their genre and moods.", "Bad books take points away.", "3 stars change nothing."]),
          ("books/services/recommender.py", "def score_book", 11, "Three parts, one score", ["`possible` is the biggest number of points for this user.", "A new user has only the mood part, and the score still works."]),
          ("books/services/recommender.py", "same_genre = ", 3, "Say why", ["The reason names a book that the user really liked.", "Without a reason, the book is not suggested."])],
    run=RUN, open="http://127.0.0.1:8000/suggest/",
    build=["Write `learn_taste` and `score_book` in `services/recommender.py`.", "Add `find_reasons` and `recommend`.", "Create `RecommendForm` with moods and genre.", "Write the `suggest` view and URL.", "Create `suggest.html` and `_result.html`.", "Rate three books and test with the mood Exciting."],
    expected=["Your best matches come first, each with a percentage", "Every book shows one or more reasons", "Books on your reading list are never suggested"],
    mistakes=[("`division by zero`", "A new user has no ratings. Check `possible` before you divide."),
              ("The same books are suggested again", "Leave out books that are already on the reading list."),
              ("One bad rating removes a full genre", "Add all points of a genre together before you decide.")],
    task=["Turn ratings into points for genres and moods.", "Give every unread book a score from 0 to 100.", "Write a reason for each suggestion.", "Sort by score and show the best six."],
    done=["Two mystery books with 5 stars bring more mystery books to the top", "A new user gets suggestions after choosing only a mood"],
    extra="Give extra points to books by an author the user liked.",
    quiz=[("How many points does a 5-star rating add?", "2, because 5 - 3 = 2."),
          ("Why do we show reasons?", "So the user can understand and trust the suggestion."),
          ("What is content-based recommendation?", "It compares the books, not the users.")])
