from kit import RUN, HOST
from text import K

def code(o):
    o.write(K.S + "safety.py", '''
"""Finds words that may mean a person is in danger. Then the page shows help contacts.

A word list is simple and will miss things. That is why the help numbers are on every page.
This check never diagnoses anything, and the text is never sent to an AI.
"""
import re

CRISIS_PHRASES = [
    "suicide", "suicidal", "kill myself", "killing myself", "end my life", "ending my life",
    "take my own life", "want to die", "wanna die", "wish i was dead", "wish i were dead",
    "better off dead", "better off without me", "do not want to live", "dont want to live",
    "do not want to be alive", "dont want to be alive", "no reason to live", "end it all",
    "hurt myself", "hurting myself", "harm myself", "harming myself", "self harm",
    "cut myself", "cutting myself", "marna chahta", "marna chahti", "mar jana chahta",
    "mar jana chahti", "jeena nahi chahta", "jeena nahi chahti", "khudkushi", "aatmahatya",
]


def clean(text):
    """Small letters, no apostrophes, and single spaces between words."""
    text = text.lower().replace("'", "").replace("\\u2019", "")
    return " ".join(re.findall(r"\\w+", text))


def needs_help(text):
    words = f" {clean(text)} "
    return any(f" {phrase} " in words for phrase in CRISIS_PHRASES)
''')
    o.write(K.S + "patterns.py", '''
"""Finds simple patterns in the journal. It shows what happens together, not why."""
import re
from collections import defaultdict
from datetime import timedelta

from .safety import needs_help

SMALL_WORDS = set("""about after again also back been before could does done down each even ever
every from have here into just like made make more most much only other over really same some still
than that their them then there these they thing things this today very want went were what when
where which while will with would your did not and the was for had got felt feel feeling bit lot
too but out all day days class both because""".split())


def average(numbers):
    numbers = list(numbers)
    return round(sum(numbers) / len(numbers), 1) if numbers else None


def compare_weeks(entries, today):
    """Average mood of the last 7 days and of the 7 days before."""
    week, before = today - timedelta(days=7), today - timedelta(days=14)
    return {
        "this_week": average(e.mood for e in entries if week < e.date <= today),
        "last_week": average(e.mood for e in entries if before < e.date <= week),
    }


def word_moods(entries):
    """For every word: the moods of the entries where it appears."""
    moods = defaultdict(list)
    for entry in entries:
        if needs_help(entry.text):
            continue  # very hard days are left out of the word lists
        words = set(re.findall(r"[a-z]{3,}", entry.text.lower())) - SMALL_WORDS
        for word in words:
            moods[word].append(entry.mood)
    return moods


def find_words(entries, limit=5):
    """Words from 2 or more entries, split into better days and harder days."""
    usual = average(e.mood for e in entries)
    found = [
        {"word": word, "times": len(moods), "average": average(moods)}
        for word, moods in word_moods(entries).items() if len(moods) >= 2
    ]
    found.sort(key=lambda f: (f["average"], f["word"]))
    better = [f for f in reversed(found) if f["average"] > usual]
    harder = [f for f in found if f["average"] < usual]
    return better[:limit], harder[:limit]
''')
    o.replace(K.V, "from django.shortcuts", "from django.utils import timezone\nfrom django.shortcuts")
    # keep the imports in alphabetical order
    o.replace(K.V, "from django.utils import timezone\nfrom django.shortcuts import get_object_or_404, redirect, render\n", "from django.shortcuts import get_object_or_404, redirect, render\nfrom django.utils import timezone\n")
    o.replace(K.V, "import Entry, JournalLock\n", "import Activity, Entry, JournalLock\n")
    o.replace(K.V, "open_journal, private_page\n", "open_journal, private_page\nfrom .services.patterns import average, compare_weeks, find_words\nfrom .services.safety import needs_help\n")
    o.replace(K.V, '''    return render(request, "journal/entry_detail.html", {"entry": entry})
''', '''    context = {"entry": entry, "needs_help": needs_help(entry.text)}
    if not context["needs_help"]:
        context["activities"] = Activity.objects.filter(
            lowest_mood__lte=entry.mood, highest_mood__gte=entry.mood)[:3]
    return render(request, "journal/entry_detail.html", context)
''')
    o.append(K.V, '''

@login_required
@private_page
def patterns(request):
    entries = list(request.user.entries.all())
    better, harder = find_words(entries)
    context = {
        "count": len(entries),
        "average": average(entry.mood for entry in entries),
        "weeks": compare_weeks(entries, timezone.localdate()),
        "better": better, "harder": harder,
    }
    return render(request, "journal/patterns.html", context)
''')
    K.url(o, "entry_delete", '    path("patterns/", views.patterns, name="patterns"),\n')
    D = K.T + "entry_detail.html"
    o.replace(D, '''<div class="card mt-3">
''', '''{% if needs_help %}{% include "journal/_help_box.html" %}{% endif %}
<div class="card mt-3">
''')
    o.replace(D, '''  </div>
</div>
{% endblock %}''', '''  </div>
</div>
{% if activities %}
<h2 class="h5 mt-4">Something small you could do, if you like</h2>
<div class="row g-3">
  {% for activity in activities %}
  <div class="col-md-4"><div class="card card-body h-100">
    <strong>{{ activity.title }}</strong>
    <span class="small text-secondary">about {{ activity.minutes }} min</span>
    <p class="small mb-0 mt-2">{{ activity.steps }}</p>
  </div></div>
  {% endfor %}
</div>
{% endif %}
{% endblock %}''')
    o.write(K.T + "_help_box.html", '''
<div class="card card-body mt-3 help-box" role="alert">
  <h2 class="h5">You do not have to carry this alone</h2>
  <p>Some words here sound very heavy. Please talk to someone now. You can call even if you are not sure.</p>
  {% include "journal/_contacts.html" %}
  <p class="mb-0 mt-3">If you can, stay near a person you trust and tell them how you feel.</p>
</div>
''')
    o.append("journal/static/journal/style.css", "\n.help-box { background: var(--soft); border: 2px solid var(--brand); }\n")
    K.page(o, "patterns.html", "Patterns", '''
<h1 class="h3">Patterns</h1>
{% if count < 3 %}
<p>There is not enough to compare yet. Patterns appear after 3 entries, whenever you like to write them.</p>
{% else %}
<div class="row g-3 mb-3">
  <div class="col-md-4"><div class="card card-body">
    <span class="text-secondary">Average mood (1 to 5)</span><strong class="fs-2">{{ average }}</strong></div></div>
  <div class="col-md-4"><div class="card card-body">
    <span class="text-secondary">Last 7 days</span><strong class="fs-2">{{ weeks.this_week|default_if_none:"no entries" }}</strong></div></div>
  <div class="col-md-4"><div class="card card-body">
    <span class="text-secondary">7 days before</span><strong class="fs-2">{{ weeks.last_week|default_if_none:"no entries" }}</strong></div></div>
</div>
<div class="row g-3">
  <div class="col-lg-6"><div class="card card-body h-100">
    <h2 class="h5">Words on your better days</h2>
    {% include "journal/_words.html" with words=better %}
  </div></div>
  <div class="col-lg-6"><div class="card card-body h-100">
    <h2 class="h5">Words on your harder days</h2>
    {% include "journal/_words.html" with words=harder %}
  </div></div>
</div>
<p class="text-secondary mt-3">These numbers show what appears together. They do not show the reason,
  and they are not a medical result.</p>
{% endif %}''')
    o.write(K.T + "_words.html", '''
<ul class="list-group list-group-flush">
  {% for item in words %}
  <li class="list-group-item d-flex justify-content-between">
    <span><strong>{{ item.word }}</strong> <small class="text-secondary">in {{ item.times }} entries</small></span>
    <span>average mood {{ item.average }}</span>
  </li>
  {% empty %}
  <li class="list-group-item">No repeated words yet.</li>
  {% endfor %}
</ul>
''')
    K.nav(o, "Journal", "patterns", "Patterns", start=False)
    b = K.T + "base.html"
    # Patterns belongs to the group for logged-in users.
    text = (o.root / b).read_text()
    link = '''          <li class="nav-item"><a class="nav-link" href="{% url 'patterns' %}">Patterns</a></li>\n'''
    o.replace(b, link + "          {% if user.is_authenticated %}\n", "          {% if user.is_authenticated %}\n" + link)

LESSON = dict(
    title="Main logic: patterns and safety",
    goal="Find words that appear on better and harder days, and show help contacts when an entry sounds very heavy.",
    outcomes=["Group moods by word", "Compare two weeks with averages", "Write a careful safety check"],
    analogy="Imagine a notebook where you mark every rainy day and what you wore. After some weeks you see what often goes together. The notebook cannot tell you why it rains.",
    concepts=[("defaultdict", "A dictionary that makes an empty list for each new word."),
              ("Average", "All numbers added together, divided by how many there are."),
              ("Safety check", "A rule that puts help first. It runs before everything else.")],
    code=[(K.S + "safety.py", "def needs_help", 3, "Help comes first", ["Spaces on both sides mean whole phrases only.", "A match shows help contacts. It is not a diagnosis.", "The list can miss things, so help is on every page."]),
          (K.S + "patterns.py", "def word_moods", 11, "Collect moods for each word", ["`set` counts a word once for each entry.", "Very hard days are left out of the word lists."]),
          (K.S + "patterns.py", "found = [", 8, "Better and harder days", ["Only words from 2 or more entries are used.", "We compare each word with your usual mood."])],
    run=RUN, open=f"{HOST}/patterns/",
    build=["Write `services/safety.py` and the help box first.", "Show the help box at the top of the entry page.", "Write `services/patterns.py`.", "Create the patterns page.", "Suggest up to 3 activities that fit the mood.", "Test with at least 3 invented entries."],
    expected=["Repeated words appear with an average mood", "An entry with crisis words shows Tele-MANAS 14416 and 112 at the top", "Such an entry shows no activities, only help"],
    mistakes=[("Patterns are empty", "Write 3 or more entries and use some words twice."),
              ("`don't` is not found", "Remove apostrophes from the text before you compare."),
              ("The page says a word makes you sad", "Wrong idea. We only show what appears together, never the reason.")],
    task=["Write a check for crisis phrases and show help contacts.", "Calculate the average mood of the last two weeks.", "Find words on better and harder days.", "Suggest 3 small activities that fit the mood."],
    done=["Your friend can explain the numbers without your help", "Every page, also this one, shows the help numbers"],
    extra="Ask a counsellor at your college which phrases are missing in the list.",
    quiz=[("Does the app diagnose an illness?", "No. Only a doctor or counsellor can do that."),
          ("Why are help contacts on every page?", "The word list can miss things, so help must always be visible."),
          ("The word exam has a low average. Does the exam cause the low mood?", "We cannot know. They only appear together.")])
