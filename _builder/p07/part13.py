from common import *


def code(o):
    o.write("reviews/services/similarity.py", '''
"""Finds copied reviews with TF-IDF and cosine similarity, in plain Python."""
import math
import re
from collections import Counter


def get_words(text):
    return re.findall(r"[a-z0-9']+", text.lower())


def make_vectors(texts):
    """One dictionary per text: {word: weight}. Rare words get a bigger weight."""
    counts = [Counter(get_words(text)) for text in texts]
    seen_in = Counter(word for count in counts for word in count)
    total = len(texts)
    return [
        {word: n * (math.log((1 + total) / (1 + seen_in[word])) + 1) for word, n in count.items()}
        for count in counts
    ]


def cosine(a, b):
    """1 means the same words. 0 means no common word."""
    dot = sum(weight * b.get(word, 0) for word, weight in a.items())
    size = math.sqrt(sum(x * x for x in a.values()) * sum(x * x for x in b.values()))
    return dot / size if size else 0


def most_similar(text, others):
    """Returns (similarity, other text) for the closest other review."""
    if not others:
        return 0, ""
    first, *rest = make_vectors([text, *others])
    scores = [cosine(first, vector) for vector in rest]
    best = max(scores)
    return best, others[scores.index(best)]
''')
    o.write("reviews/services/rules.py", '''
"""Looks for suspicious signs in a review. No AI needed."""
import re
from collections import Counter

from .similarity import get_words, most_similar

SALES_WORDS = ["buy now", "must buy", "limited offer", "best ever", "guaranteed", "best seller",
               "best quality", "highly recommended", "100%"]
GOOD_WORDS = {"amazing", "best", "excellent", "good", "great", "happy", "love", "nice", "perfect"}
BAD_WORDS = {"bad", "broke", "broken", "fake", "poor", "refused", "stopped", "useless", "waste", "worst"}
SMALL_WORDS = {"a", "an", "and", "are", "but", "for", "i", "in", "is", "it", "my", "of", "on",
               "so", "the", "this", "to", "too", "very", "was", "with"}


def find_signs(text, rating, other_texts):
    """Returns the suspicious signs in one review."""
    signs = [
        check_repeats(text), check_capitals(text), check_marks(text),
        check_sales(text), check_short(text, rating), check_rating(text, rating),
        check_copy(text, other_texts),
    ]
    return [sign for sign in signs if sign]


def add_points(signs):
    return min(100, sum(sign["points"] for sign in signs))


def make_sign(name, points, reason):
    return {"name": name, "points": points, "reason": reason}


def check_repeats(text):
    counts = Counter(word for word in get_words(text) if word not in SMALL_WORDS)
    word, times = counts.most_common(1)[0] if counts else ("", 0)
    if times >= 3:
        return make_sign("Repeated word", 25, f'The word "{word}" is used {times} times.')


def check_capitals(text):
    words = re.findall(r"\\b[A-Z]{3,}\\b", text)
    if len(words) >= 3:
        return make_sign("Many capital words", 20, f"{len(words)} words are fully in capital letters.")


def check_marks(text):
    marks = text.count("!")
    if marks >= 3:
        return make_sign("Many ! marks", 15, f"The review has {marks} exclamation marks.")


def check_sales(text):
    found = [phrase for phrase in SALES_WORDS if phrase in text.lower()]
    if found:
        points = min(35, 15 + 10 * len(found))
        return make_sign("Sales words", points, "It sounds like an advertisement: " + ", ".join(found) + ".")


def check_short(text, rating):
    count = len(get_words(text))
    if count < 8 and rating in (1, 5):
        return make_sign("Very short", 20, f"Only {count} words with an extreme rating of {rating}.")


def check_rating(text, rating):
    words = set(get_words(text))
    good, bad = len(words & GOOD_WORDS), len(words & BAD_WORDS)
    if (rating >= 4 and bad >= 2 and bad > good) or (rating <= 2 and good >= 2 and good > bad):
        return make_sign("Rating does not fit", 30, f"The words do not match a rating of {rating}.")


def check_copy(text, other_texts):
    similarity, other = most_similar(text, list(other_texts))
    if similarity >= 0.8:
        reason = f'{similarity:.0%} similar to another review: "{other[:80]}..."'
        return make_sign("Copied text", 45, reason)
''')
    o.append(F, '''

class CheckForm(BootstrapMixin, forms.Form):
    review = forms.ModelChoiceField(queryset=Review.objects.none())

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["review"].queryset = Review.objects.visible_to(user)
''')
    o.replace(V, "import ImportForm, ReviewForm, SignUpForm\nfrom .models import Review\n", "import CheckForm, ImportForm, ReviewForm, SignUpForm\nfrom .models import Review\nfrom .services.rules import add_points, find_signs\n")
    o.append(V, '''

@login_required
def check_review(request):
    form = CheckForm(request.POST or None, user=request.user, initial=request.GET)
    context = {"form": form}
    if request.method == "POST" and form.is_valid():
        review = form.cleaned_data["review"]
        others = Review.objects.visible_to(request.user).exclude(pk=review.pk)
        signs = find_signs(review.text, review.rating, others.values_list("text", flat=True)[:500])
        context["result"] = {"review": review, "signs": signs, "score": add_points(signs)}
    return render(request, "reviews/check.html", context)
''')
    o.replace(U, "]\n", '''    path("check/", views.check_review, name="check_review"),
]
''')
    o.write(T + "check.html", page("Check", '''
<div class="row g-4">
  <div class="col-lg-4">
    <h1 class="h3">Check a review</h1>
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "reviews/_fields.html" %}
      <button class="btn btn-brand" type="submit">Find suspicious signs</button>
    </form>
    <p class="mt-3">Not in the list? <a href="{% url 'review_create' %}">Add a review</a></p>
  </div>
  <div class="col-lg-8">
    {% if result %}
      <h2 class="h4">Result for {{ result.review.product }}</h2>
      {% include "reviews/_result.html" %}
    {% else %}
      <p class="text-secondary mt-lg-5">Choose a review. The result will appear here.</p>
    {% endif %}
  </div>
</div>'''))
    o.write(T + "_result.html", '''
<blockquote class="card card-body bg-light">
  {{ result.review.text }}
  <small class="text-secondary mt-1">Rating given: {{ result.review.rating }} / 5</small>
</blockquote>
<div class="card card-body mb-3">
  <div class="d-flex justify-content-between">
    <span class="fw-semibold">
      {% if result.score >= 60 %}Many suspicious signs{% elif result.score >= 30 %}Some suspicious signs{% else %}Few suspicious signs{% endif %}
    </span>
    <span class="fs-4 fw-bold">{{ result.score }} / 100</span>
  </div>
  <div class="progress" role="progressbar" aria-label="Suspicion score"
       aria-valuenow="{{ result.score }}" aria-valuemin="0" aria-valuemax="100">
    <div class="progress-bar" style="width: {{ result.score }}%; background: var(--brand)"></div>
  </div>
  <small class="text-secondary mt-2">This is a hint, not proof. An honest review can also have these signs.</small>
</div>
<div class="card card-body">
  <h3 class="h6">Why this score?</h3>
  <ul class="mb-0">
    {% for sign in result.signs %}
      <li><strong>{{ sign.name }}</strong> (+{{ sign.points }}): {{ sign.reason }}</li>
    {% empty %}
      <li>No warning sign was found by the rules.</li>
    {% endfor %}
  </ul>
</div>
''')
    o.replace(T + "review_detail.html", '''    {{ review.text|linebreaks }}
''', '''    {{ review.text|linebreaks }}
    <a class="btn btn-brand btn-sm" href="{% url 'check_review' %}?review={{ review.pk }}">Check this review</a>
''')
    first_private_nav(o, "check_review", "Check")


LESSON = dict(
    title="Main logic: find suspicious signs",
    goal="Check a review with clear rules in plain Python and show the reason for every point.",
    outcomes=["Write small rule functions", "Find copied text with TF-IDF and cosine similarity", "Explain a score to the user"],
    analogy="Think of a cricket umpire. One small doubt does not mean the player is out. The umpire looks at every sign, adds them up and can explain the decision.",
    concepts=[("Rule", "A simple test, such as `three or more exclamation marks`. Each rule adds points."),
              ("TF-IDF", "Gives every word a weight. Rare words count more than common words."),
              ("Cosine similarity", "Compares two texts. 1 means the same words and 0 means no common word.")],
    code=[("reviews/services/rules.py", "def find_signs", 8, "Run all the rules", ["Every rule is one small function.", "A rule returns nothing when the review looks fine."]),
          ("reviews/services/rules.py", "def check_repeats", 5, "One rule: repeated words", ["`Counter` counts every word.", "Small words such as `the` are skipped.", "The reason is written in simple English."]),
          ("reviews/services/similarity.py", "def cosine", 5, "Compare two reviews", ["`dot` grows when both texts share important words.", "Dividing by the size makes long and short texts fair.", "80% or more similar counts as copied."])],
    run=RUN, open=URL + "check/",
    build=["Write `services/similarity.py` with TF-IDF and cosine.", "Write `services/rules.py` with 7 small rules.", "Create `CheckForm` and the `check_review` view.", "Create `check.html` and `_result.html`.", "Add a Check this review button.", "Test with both LumaDesk Lamp reviews that look the same."],
    expected=["The LumaDesk Lamp review shows the sign `Copied text`", "Every sign shows its points and its reason", "A normal review says that no warning sign was found"],
    mistakes=[("Every review is a copy", "Remove the review itself from the list with `.exclude(pk=review.pk)`."),
              ("`division by zero`", "Handle an empty text in `cosine`."),
              ("The score is more than 100", "Use `min(100, ...)` when you add the points.")],
    task=["Write rules for repeated words, capital words and exclamation marks.", "Find copied reviews with TF-IDF and cosine similarity.", "Add the points and keep the score between 0 and 100.", "Show the reason for every sign."],
    done=["Two almost equal reviews are found as copies", "The page never says that a review is surely fake"],
    extra="Add your own rule: a review that contains a phone number or a website link.",
    quiz=[("What does cosine similarity 1 mean?", "Both texts use the same words in the same proportion."),
          ("Why do we skip words like the and is?", "They are in almost every text and tell us nothing."),
          ("Why do we say signs and not proof?", "An honest person can also write a short or excited review.")])
code, LESSON = part(code, LESSON)
