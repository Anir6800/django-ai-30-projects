from common import lesson

T = "lostfound/templates/lostfound/"

def code(o):
    V = "lostfound/views.py"
    o.write("lostfound/services/matcher.py", '''
"""Compares a lost item with a found item. No AI needed."""
import re

WEIGHTS = {"Words": 25, "Category": 20, "Colour": 15, "Place": 15, "Date": 10, "Photo": 15}
COMMON_WORDS = {"the", "and", "with", "was", "has", "one", "two", "there", "inside", "near",
                "found", "lost", "left", "small", "old", "its", "from", "this", "that"}
MINIMUM_SCORE = 45


def get_words(item):
    words = re.findall(r"[a-z0-9]{3,}", f"{item.title} {item.description}".lower())
    return set(words) - COMMON_WORDS


def compare_words(lost, found):
    a, b = get_words(lost), get_words(found)
    return len(a & b) / min(len(a), len(b)) if a and b else 0


def compare_places(lost, found):
    if lost.place == found.place:
        return 1
    return 0.5 if lost.place.area == found.place.area else 0


def compare_dates(lost, found):
    days = (found.date - lost.date).days
    if days < -1:  # found before it was lost, so it is another item
        return 0
    return max(0, 1 - abs(days) / 14)


def compare_photos(lost, found):
    different = (int(lost.photo_hash, 16) ^ int(found.photo_hash, 16)).bit_count()
    # Unrelated photos still agree on about half of the 64 answers, so half counts as 0.
    return max(0, 1 - different / 32)


def compare(lost, found):
    parts = {
        "Words": compare_words(lost, found),
        "Category": int(lost.category == found.category),
        "Colour": int(lost.colour == found.colour),
        "Place": compare_places(lost, found),
        "Date": compare_dates(lost, found),
    }
    if lost.photo_hash and found.photo_hash:
        parts["Photo"] = compare_photos(lost, found)
    points = sum(WEIGHTS[name] * value for name, value in parts.items())
    possible = sum(WEIGHTS[name] for name in parts)
    reasons = [
        {"name": name, "percent": round(100 * value)} for name, value in parts.items()
    ]
    return {"score": round(100 * points / possible), "reasons": reasons}


def find_matches(item, others):
    """Items of the other kind with a good score, best first."""
    matches = []
    for other in others:
        if other.kind == item.kind:
            continue
        lost, found = (item, other) if item.kind == "lost" else (other, item)
        match = {"item": other, **compare(lost, found)}
        if match["score"] >= MINIMUM_SCORE:
            matches.append(match)
    return sorted(matches, key=lambda match: match["score"], reverse=True)
''')
    o.replace(V, "from .models import Item\n", "from .models import Item\nfrom .services.matcher import find_matches\n")
    o.append(V, '''

@login_required
def item_matches(request, pk):
    item = get_object_or_404(Item, pk=pk, owner=request.user)
    others = Item.objects.exclude(owner=request.user).select_related("place")
    context = {"item": item, "matches": find_matches(item, others)[:5]}
    return render(request, "lostfound/matches.html", context)
''')
    o.replace("lostfound/urls.py", '''name="item_photo"),
''', '''name="item_photo"),
    path("items/<int:pk>/matches/", views.item_matches, name="item_matches"),
''')
    o.write(T + "matches.html", '''
{% extends "lostfound/base.html" %}

{% block title %}Matches | Lost-and-Found{% endblock %}

{% block content %}
<a href="{% url 'item_detail' item.pk %}">Back to {{ item.title }}</a>
<h1 class="h3 mt-3">Possible matches for "{{ item.title }}"</h1>
<p class="text-secondary">The score compares both reports. It is a hint, not proof of who the owner is.</p>
{% for match in matches %}
<div class="card mb-3 overflow-hidden">
  <div class="row g-0">
    <div class="col-md-3">{% include "lostfound/_photo.html" with item=match.item %}</div>
    <div class="col-md-9 card-body">
      <div class="d-flex justify-content-between">
        <h2 class="h5">{{ match.item.title }}</h2>
        <span class="fs-4 fw-bold match-score">{{ match.score }}%</span>
      </div>
      <p class="text-secondary mb-2">{{ match.item.place }} | {{ match.item.date|date:"d M Y" }}</p>
      <div class="row g-2 mb-3">
        {% for reason in match.reasons %}
        <div class="col-6 col-lg-2 small">
          {{ reason.name }} {{ reason.percent }}%
          <div class="progress" style="height: 6px" role="progressbar" aria-label="{{ reason.name }}"
               aria-valuenow="{{ reason.percent }}" aria-valuemin="0" aria-valuemax="100">
            <div class="progress-bar" style="width: {{ reason.percent }}%; background: var(--brand)"></div>
          </div>
        </div>
        {% endfor %}
      </div>
      <a href="{% url 'item_detail' match.item.pk %}">Open item</a>
    </div>
  </div>
</div>
{% empty %}
<div class="alert alert-info">No good match yet. Check again tomorrow, because new items are added every day.</div>
{% endfor %}
{% endblock %}
''')
    o.replace(T + "item_detail.html", '''    <a class="btn btn-outline-secondary btn-sm"''', '''    <a class="btn btn-brand btn-sm" href="{% url 'item_matches' item.pk %}">Find matches</a>
    <a class="btn btn-outline-secondary btn-sm"''')

LESSON = lesson(
    title="Main logic: the match score",
    goal="Compare lost and found items with plain Python and show the best matches with reasons.",
    outcomes=["Turn text into a set of words", "Give points for each kind of match", "Sort results from best to worst"],
    analogy="Imagine a clerk who gives marks like a teacher: words 25, category 20, colour 15, place 15, photo 15 and date 10. The report with the most marks comes first.",
    concepts=[("Weighted score", "Important clues get more points. Here words and category count most."),
              ("Set of words", "Words without duplicates. `a & b` gives the words in both reports."),
              ("XOR and bit_count", "Counts how many of the 64 photo answers are different.")],
    code=[("lostfound/services/matcher.py", "def compare_words", 3, "Compare the words", ["Common words such as `with` do not count.", "If the shorter report has 8 words and 4 are shared, the result is 0.5."]),
          ("lostfound/services/matcher.py", "def compare_dates", 5, "Compare the dates", ["An item found before it was lost gets 0.", "Each extra day takes away one fourteenth, so 14 days gives 0."]),
          ("lostfound/services/matcher.py", "    points = sum", 6, "Add up the points", ["Without a photo, `possible` is 85 and not 100. So nobody loses points for a missing photo.", "The reasons are shown on the page, so users can judge for themselves."])],
    open="http://127.0.0.1:8000/items/",
    build=["Write `services/matcher.py`.", "Start with `compare_words` and test it in the shell.", "Add place, date and photo.", "Join everything in `compare`.", "Write the `item_matches` view and URL.", "Create `matches.html`."],
    expected=["Report a lost blue bottle with `samples/lost_bottle.jpg`", "The blue bottle with a star sticker comes first", "Small bars show the reason for every match"],
    mistakes=[("Every item matches", "Check that you skip items of the same kind and use a minimum score."),
              ("`invalid literal for int() with base 16`", "Compare photos only when both items have a `photo_hash`."),
              ("The score is higher than 100", "Every part must be between 0 and 1 before you multiply it.")],
    task=["Write a function that compares the words of two items.", "Compare category, colour, place, date and photo.", "Join them into one score from 0 to 100.", "Show the five best matches with their reasons."],
    done=["The two bottles have a high score", "The calculator is not in the results for the bottle"],
    extra="Change the weights and see how the order of the results changes.",
    quiz=[("Why do we not count words like with and the?", "They are in most reports, so they tell us nothing."),
          ("What happens when one item has no photo?", "The photo part is skipped and the score uses the other parts."),
          ("Does a score of 90% prove who the owner is?", "No. It is only a hint. A person must check.")])
