from kit import RUN, HOST
from text import K

def code(o):
    o.write(K.S + "__init__.py", "")
    o.write(K.S + "matcher.py", '''
"""Finds students who can swap skills in both directions. No AI needed."""


def two_way(give, get):
    """Harmonic mean: high only when both sides are high, and 0 when one side is 0."""
    if give + get == 0:
        return 0
    return 2 * give * get / (give + get)


def share(part, whole):
    return len(part) / len(whole) if whole else 0


def names(skills):
    return {skill.name for skill in skills.all()}


def score_person(me, person):
    i_teach = names(me.teaches) & names(person.learns)
    they_teach = names(person.teaches) & names(me.learns)
    give = share(i_teach, names(person.learns))
    get = share(they_teach, names(me.learns))
    times = set(me.free_times) & set(person.free_times)
    score = 80 * two_way(give, get) + 20 * share(times, me.free_times)
    return {
        "person": person,
        "score": round(score),
        "i_teach": sorted(i_teach),
        "they_teach": sorted(they_teach),
        "times": [label for key, label in person.TIMES if key in times],
        "both_ways": bool(i_teach and they_teach),
    }


def find_matches(me, people):
    """Two-way matches first. People with nothing to swap are left out."""
    matches = [score_person(me, person) for person in people]
    useful = [m for m in matches if m["i_teach"] or m["they_teach"]]
    return sorted(useful, key=lambda m: (not m["both_ways"], -m["score"]))
''')
    o.replace(K.V, "import Profile, Skill\n", "import Profile, Skill\nfrom .services.matcher import find_matches\n")
    o.append(K.V, '''

def open_people(user):
    """Profiles that other students agreed to show."""
    people = Profile.objects.filter(is_open=True).exclude(user=user)
    return people.prefetch_related("teaches", "learns")


@login_required
def match_list(request):
    me = Profile.objects.filter(user=request.user).first()
    if me is None:
        messages.info(request, "Please make your profile first, so we can compare.")
        return redirect("profile_edit")
    matches = find_matches(me, open_people(request.user))
    return render(request, "exchange/match_list.html", {"me": me, "matches": matches})
''')
    K.url(o, "profile_edit", '''
    path("matches/", views.match_list, name="match_list"),
''')
    K.page(o, "match_list.html", "Matches", '''
<h1 class="h3">People you can swap with</h1>
<p class="text-secondary">
  You want: {% for skill in me.learns.all %}<span class="badge text-bg-primary">{{ skill }}</span> {% endfor %}
</p>
<div class="row g-3">
  {% for match in matches %}
  <div class="col-lg-6">
    <div class="card h-100"><div class="card-body">
      <span class="badge badge-score float-end">{{ match.score }}% match</span>
      <h2 class="h5 mb-1">{{ match.person.name }}</h2>
      <p class="mb-2">{% if match.both_ways %}<span class="badge text-bg-success">Two-way swap</span>
        {% else %}<span class="badge text-bg-secondary">One way only</span>{% endif %}</p>
      <ul class="small mb-0">
        <li>They can teach you: <strong>{{ match.they_teach|join:", "|default:"nothing on your list" }}</strong></li>
        <li>You can teach them: <strong>{{ match.i_teach|join:", "|default:"nothing on their list" }}</strong></li>
        <li>Both free: {{ match.times|join:", "|default:"no common time yet" }}</li>
      </ul>
      <!-- request -->
    </div></div>
  </div>
  {% empty %}
  <p>No partners yet. Add more skills to <a href="{% url 'profile_edit' %}">your profile</a>.</p>
  {% endfor %}
</div>''')
    o.append("exchange/static/exchange/style.css", "\n.badge-score { background: var(--brand); font-size: .9rem; }\n")
    K.nav(o, "My profile", "match_list", "Matches")

LESSON = dict(
    title="Main logic: two-way matching",
    goal="Find students where both sides win, and give each pair a fair score.",
    outcomes=["Compare lists with Python sets", "Use the harmonic mean for a two-way score", "Sort by more than one rule"],
    analogy="Swapping skills is like swapping cricket cards. A swap works only if I have a card you want and you have a card I want. If only one side is happy, there is no swap.",
    concepts=[("Set", "A group with no duplicates. `a & b` gives the items in both."),
              ("Harmonic mean", "2 x a x b / (a + b). It is 0 when one side is 0."),
              ("Sort key", "A tuple of rules. Python uses the second rule when the first is equal.")],
    code=[(K.S + "matcher.py", "def two_way", 5, "Fair to both sides", ["If one side gets nothing, the result is 0.", "A normal average would still give 50%."]),
          (K.S + "matcher.py", "i_teach = names", 6, "Build the score", ["`give` is the part of their wish list that I can teach.", "`get` is the part of my wish list that they can teach.", "Common free times add up to 20 points."]),
          (K.S + "matcher.py", "def find_matches", 5, "Best swap first", ["People with nothing to swap are removed.", "Two-way swaps come before one-way ones."])],
    run=RUN, open=f"{HOST}/matches/",
    build=["Write `services/matcher.py`.", "Write the `match_list` view and URL.", "Create `match_list.html`.", "Add Matches to the menu.", "Test: teach Python Programming and Excel, and learn Guitar and Photography."],
    expected=["Two-way swaps are at the top with a green badge", "Every match shows who teaches what", "One-way matches have at most 20%"],
    mistakes=[("No matches are found", "Run `seed_demo`, then add more skills to your profile."),
              ("`ZeroDivisionError`", "Return 0 when both sides are 0, before you divide."),
              ("The page asks for a profile first", "This is correct. It needs your two lists.")],
    task=["Find what I can teach the other student.", "Find what the other student can teach me.", "Join both numbers with the harmonic mean.", "Show two-way swaps first."],
    done=["You can calculate one score with pen and paper", "Hidden profiles are not in the list"],
    extra="Add a filter that shows only two-way swaps.",
    quiz=[("give = 1 and get = 0. What is the two-way value?", "0, because one side gets nothing."),
          ("give = 0.5 and get = 1. What is the harmonic mean?", "2 x 0.5 x 1 / 1.5 = 0.67"),
          ("Why do we not use a normal average?", "It would give a good score to a swap that helps only one side.")])
