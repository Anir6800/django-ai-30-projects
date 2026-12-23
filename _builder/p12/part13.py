from kit import RUN, HOST
from text import K

def code(o):
    o.write(K.S + "__init__.py", "")
    o.write(K.S + "matcher.py", '''
"""Finds good teammates with simple set maths. No AI needed."""
WEIGHTS = {"skills": 60, "interests": 20, "days": 20}  # together 100


def jaccard(first, second):
    """Shared items divided by all different items: 0 is nothing shared, 1 is the same."""
    first, second = set(first), set(second)
    if not first | second:
        return 0
    return len(first & second) / len(first | second)


def score_person(person, owner, missing):
    """Compares one profile with the idea's owner and the skills that are still missing."""
    skills = {skill.name for skill in person.skills.all()}
    covers = skills & missing
    score = (
        WEIGHTS["skills"] * (len(covers) / len(missing) if missing else 0)
        + WEIGHTS["interests"] * jaccard(person.interests, owner.interests)
        + WEIGHTS["days"] * jaccard(person.free_days, owner.free_days)
    )
    return {
        "person": person,
        "score": round(score),
        "covers": sorted(covers),
        "shared_interests": [n for n in person.interest_names() if n in owner.interest_names()],
        "shared_days": [n for n in person.day_names() if n in owner.day_names()],
    }


def rank_people(people, owner, missing):
    """Best match first. People who cover no missing skill are left out."""
    matches = [score_person(person, owner, set(missing)) for person in people]
    useful = [match for match in matches if match["covers"]]
    return sorted(useful, key=lambda m: (-m["score"], m["person"].name))


def suggest_team(matches, missing, size=3):
    """Picks again and again the person who covers most of what is still missing."""
    left, team = set(missing), []

    def gain(match):
        return len(left & set(match["covers"])), match["score"]

    while left and len(team) < size:
        best = max(matches, key=gain, default=None)
        if best is None or gain(best)[0] == 0:
            break
        team.append(best)
        left -= set(best["covers"])
    return team, sorted(left)
''')
    o.replace(K.M, '''    objects = IdeaQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title
''', '''    objects = IdeaQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title

    def missing_skills(self):
        """Needed skills that the owner does not have."""
        needed = {skill.name for skill in self.skills.all()}
        profile = Profile.objects.filter(user=self.owner).first()
        have = {skill.name for skill in profile.skills.all()} if profile else set()
        return needed - have
''')
    o.replace(K.V, "import Profile, ProjectIdea\n", "import Profile, ProjectIdea\nfrom .services.matcher import rank_people, suggest_team\n")
    o.append(K.V, '''

@login_required
def matches(request, pk):
    idea = get_object_or_404(ProjectIdea, pk=pk, owner=request.user)
    owner = Profile.objects.filter(user=request.user).first()
    if owner is None:
        messages.info(request, "Please make your profile first, so we can compare.")
        return redirect("profile_edit")
    missing = idea.missing_skills()
    people = Profile.objects.filter(is_open=True).exclude(user=request.user)
    ranked = rank_people(people.prefetch_related("skills"), owner, missing)
    team, uncovered = suggest_team(ranked, missing)
    context = {"idea": idea, "missing": sorted(missing), "matches": ranked,
               "team": team, "uncovered": uncovered}
    return render(request, "teams/matches.html", context)
''')
    K.url(o, "idea_delete", '''
    path("ideas/<int:pk>/matches/", views.matches, name="matches"),
''')
    K.page(o, "matches.html", "Matches", '''
<a href="{% url 'idea_detail' idea.pk %}">Back to the idea</a>
<h1 class="h3 mt-3">Teammates for {{ idea.title }}</h1>
<p>Skills still missing:
  {% for skill in missing %}<span class="badge text-bg-warning">{{ skill }}</span>
  {% empty %}none, your team has every skill{% endfor %}</p>

{% if team %}
<div class="card card-body mb-4 team-box">
  <h2 class="h6">Suggested small team</h2>
  <p class="mb-1">{% for match in team %}<strong>{{ match.person.name }}</strong>
    ({{ match.covers|join:", " }}){% if not forloop.last %} + {% endif %}{% endfor %}</p>
  <p class="mb-0 small">{% if uncovered %}Nobody was found for: {{ uncovered|join:", " }}.
    {% else %}Together they cover every missing skill.{% endif %}</p>
</div>
{% endif %}

<div class="row g-3">
  {% for match in matches %}
  <div class="col-lg-6">
    <div class="card h-100"><div class="card-body">
      <span class="badge badge-score float-end">{{ match.score }}% match</span>
      <h2 class="h5 mb-1">{{ match.person.name }}</h2>
      <p class="text-secondary mb-2">{{ match.person.course }}</p>
      <ul class="small mb-0">
        <li>Can cover: <strong>{{ match.covers|join:", " }}</strong></li>
        <li>Same interests: {{ match.shared_interests|join:", "|default:"none" }}</li>
        <li>Same free days: {{ match.shared_days|join:", "|default:"none" }}</li>
      </ul>
      <!-- invite -->
    </div></div>
  </div>
  {% empty %}
  <p>No matching students yet. Try again later or ask in your class.</p>
  {% endfor %}
</div>''')
    o.append("teams/static/teams/style.css", '''
.badge-score { background: var(--brand); font-size: .9rem; }
.team-box { background: var(--soft); }
''')
    o.replace(K.T + "idea_detail.html", '''    {% if idea.owner == user %}
''', '''    {% if idea.owner == user %}
    <a class="btn btn-brand btn-sm" href="{% url 'matches' idea.pk %}">Find teammates</a>
''')

LESSON = dict(
    title="Main logic: match people and skills",
    goal="Give every student a match score and suggest a small team that covers the missing skills.",
    outcomes=["Compare lists with Python sets", "Combine three numbers into one score", "Build a team step by step with a greedy method"],
    analogy="You are packing for a trip with friends. You check what is missing from the bag, then ask the friend who has the most missing things first. You repeat until the bag is complete.",
    concepts=[("Jaccard similarity", "Shared items divided by all different items. 2 shared out of 4 gives 0.5."),
              ("Weight", "How important one part is. Skills count 60, interests 20 and free days 20."),
              ("Greedy method", "Always take the best next choice, and repeat.")],
    code=[(K.S + "matcher.py", "def jaccard", 6, "Compare two lists", ["`&` means in both. `|` means in at least one.", "Empty lists give 0, so we never divide by zero."]),
          (K.S + "matcher.py", "skills = {skill", 7, "Three parts, one score", ["Missing skills that this person covers count most.", "Interests and free days add up to 40 more points."]),
          (K.S + "matcher.py", "def suggest_team", 16, "Build the team", ["Pick the person who covers most of what is left.", "Remove those skills and repeat, up to 3 people."])],
    run=RUN, open=f"{HOST}/ideas/",
    build=["Write `services/matcher.py`.", "Add `missing_skills` to the idea model.", "Write the `matches` view and URL.", "Create `matches.html`.", "Add a Find teammates button for the owner.", "Test with your own idea and the sample students."],
    expected=["Every match shows a score and its reasons", "The best match is at the top", "The box suggests a team that covers the missing skills"],
    mistakes=[("No matches are found", "Run `seed_demo`, and choose skills that you do not have yourself."),
              ("`division by zero`", "Handle an idea where no skill is missing."),
              ("The app asks for a profile first", "This is correct. It needs your interests and free days.")],
    task=["Write a function that compares two lists.", "Give each student a score out of 100.", "Show why each student matches.", "Suggest up to 3 people who cover the missing skills together."],
    done=["You can explain one score with pen and paper", "Hidden profiles are not in the list"],
    extra="Let the user change the weights with three sliders.",
    quiz=[("A = {web, ai} and B = {web, games}. What is the Jaccard value?", "1 shared out of 3 different items, so about 0.33."),
          ("Why do skills have the biggest weight?", "The main purpose is to fill the missing skills."),
          ("What does a greedy method do?", "It takes the best next choice again and again.")])
