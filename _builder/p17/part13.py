from kit import RUN, HOST
from text import K

def code(o):
    o.write(K.S + "__init__.py", "")
    o.write(K.S + "planner.py", '''
"""Builds one week with rest days. Simple rules, no AI, and the same answer every time."""
from collections import Counter

from fitness.models import Exercise

# Which days of the week have a workout. The others are rest days.
WORKOUT_DAYS = {
    2: [0, 3], 3: [0, 2, 4], 4: [0, 1, 3, 5], 5: [0, 1, 2, 4, 5], 6: [0, 1, 2, 3, 4, 5],
}
# Each goal changes the main areas from workout to workout, so one area can rest.
FOCUS = {
    "general": [("legs", "core"), ("upper", "cardio"), ("stretch", "cardio")],
    "strength": [("legs", "core"), ("upper", "stretch"), ("legs", "cardio"), ("upper", "core")],
    "stamina": [("cardio", "legs"), ("cardio", "core"), ("cardio", "stretch")],
    "flexibility": [("stretch", "core"), ("stretch", "legs"), ("stretch", "upper")],
}
WARM_UP = {"name": "Warm-up", "minutes": 3,
           "how_to": "Walk slowly on the spot and make easy circles with your arms."}
COOL_DOWN = {"name": "Cool-down", "minutes": 2,
             "how_to": "Walk slower and slower, then breathe calmly."}


def fits(exercise, profile):
    """True when level, equipment and limits all match."""
    return (
        exercise.level <= profile.level
        and exercise.equipment in ["none", *profile.equipment]
        and not set(exercise.avoid_for) & set(profile.limits)
        and (exercise.low_impact or not profile.low_impact)
    )


def fill_day(pool, focus, minutes, used):
    """Adds exercises until the time is full. Nothing appears twice on one day."""
    chosen, areas = [], Counter()
    left = minutes - WARM_UP["minutes"] - COOL_DOWN["minutes"]
    while True:
        options = [e for e in pool if e not in chosen and e.minutes <= left]
        if not options:
            return chosen
        best = min(options, key=lambda e: (
            e.muscle not in focus, areas[e.muscle], used[e.name], e.name))
        chosen.append(best)
        areas[best.muscle] += 1
        used[best.name] += 1
        left -= best.minutes


def as_step(exercise):
    return {"name": exercise.name, "minutes": exercise.minutes, "how_to": exercise.how_to,
            "muscle": exercise.muscle}


def build_week(profile, exercises):
    """Returns 7 days. Each day has a number, a title, the minutes and the steps."""
    pool = [exercise for exercise in exercises if fits(exercise, profile)]
    names, used, week = dict(Exercise.MUSCLES), Counter(), []
    for number in range(7):
        if number not in WORKOUT_DAYS[profile.days] or not pool:
            week.append({"number": number, "title": "Rest day", "minutes": 0, "steps": []})
            continue
        turn = WORKOUT_DAYS[profile.days].index(number)
        focus = FOCUS[profile.goal][turn % len(FOCUS[profile.goal])]
        chosen = fill_day(pool, focus, profile.minutes, used)
        steps = [WARM_UP, *(as_step(exercise) for exercise in chosen), COOL_DOWN]
        week.append({
            "number": number,
            "title": " + ".join(names[area] for area in focus),
            "minutes": sum(step["minutes"] for step in steps),
            "steps": steps,
        })
    return week
''')
    V = K.V
    o.replace(V, "import Exercise, Profile\n", "import Exercise, Profile\nfrom .services.planner import build_week, fits\n")
    o.append(V, '''

@login_required
def planner(request):
    profile = Profile.objects.filter(user=request.user).first()
    if profile is None:
        messages.info(request, "Tell us your days, minutes and limits first.")
        return redirect("profile_edit")
    exercises = list(Exercise.objects.visible_to(request.user))
    context = {
        "profile": profile,
        "week": build_week(profile, exercises),
        "fitting": sum(fits(exercise, profile) for exercise in exercises),
        "total": len(exercises),
    }
    return render(request, "fitness/planner.html", context)
''')
    K.url(o, "profile_edit", '    path("planner/", views.planner, name="planner"),\n')
    K.page(o, "planner.html", "My week", '''
<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">Your week</h1>
  <a class="btn btn-outline-secondary btn-sm" href="{% url 'profile_edit' %}">Change my answers</a>
</div>
<p>{{ fitting }} of {{ total }} exercises fit your level, equipment{% if profile.limits %}, sore areas{% endif %}{% if profile.low_impact %} and low-impact choice{% endif %}.
  {% if fitting < 5 %}Your week is short because few exercises fit. A physiotherapist can suggest more.{% endif %}</p>
<!-- actions -->
<div class="row g-3">
  {% for day in week %}
  <div class="col-md-6 col-lg-4">{% include "fitness/_day.html" %}</div>
  {% endfor %}
</div>
<p class="text-secondary mt-3">You may skip any exercise. Doing less is always allowed.</p>''')
    o.write(K.T + "_day.html", '''
<div class="card h-100 {% if not day.steps %}rest-day{% endif %}">
  <div class="card-body">
    <p class="text-secondary small mb-1">Day {{ day.number|add:1 }}{% if day.steps %}, {{ day.minutes }} min{% endif %}</p>
    <h2 class="h6">{{ day.title }}</h2>
    {% for step in day.steps %}
    <details class="border-top py-1">
      <summary>{{ step.name }} <span class="text-secondary small">{{ step.minutes }} min</span></summary>
      <p class="small mb-1">{{ step.how_to }}</p>
    </details>
    {% empty %}
    <p class="mb-0">Rest, or take an easy walk if you like.</p>
    {% endfor %}
    {% block extra %}{% endblock %}
  </div>
</div>
'''.replace("    {% block extra %}{% endblock %}\n", "    <!-- log -->\n"))
    o.append("fitness/static/fitness/style.css", '''
.rest-day { background: var(--soft); }
summary { cursor: pointer; }
''')
    o.replace(K.T + "base.html", '''          <li class="nav-item"><a class="nav-link" href="{% url 'profile' %}">''', '''          <li class="nav-item"><a class="nav-link" href="{% url 'planner' %}">My week</a></li>
          <li class="nav-item"><a class="nav-link" href="{% url 'profile' %}">''')

LESSON = dict(
    title="Main logic: build a week",
    goal="Write Python rules that build a weekly plan with rest days and leave out exercises that do not fit.",
    outcomes=["Filter a list with several rules", "Fill a time limit step by step", "Spread work and rest over a week"],
    analogy="Think of packing a school bag. First you take out what you may not carry. Then you add one useful thing at a time until the bag is full.",
    concepts=[("Set", "A group without doubles. `&` finds what two sets share."),
              ("Greedy algorithm", "Take the best choice now, then repeat with what is left."),
              ("Rest day", "A day without a workout, so muscles can recover.")],
    code=[(K.S + "planner.py", "def fits", 8, "Safety first", ["All four rules must be true.", "One shared sore area is enough to leave an exercise out."]),
          (K.S + "planner.py", "while True", 10, "Fill the time", ["`options` has only exercises that still fit.", "`min` prefers the main areas and exercises used less often."]),
          (K.S + "planner.py", "WORKOUT_DAYS = {", 3, "Rest days", ["Every row leaves at least one day free.", "3 days means: workout, rest, workout, rest, workout, rest, rest."])],
    run=RUN, open=f"{HOST}/planner/",
    build=["Create the folder `fitness/services/` with an empty `__init__.py`.", "Write `fits` and test it in the shell.", "Write `fill_day` and `build_week`.", "Create the planner view and page.", "Change your sore areas and compare the plans."],
    expected=["A week with 7 cards and clear rest days", "Each workout starts with a warm-up and ends with a cool-down", "With a sore knee, knee exercises are missing"],
    mistakes=[("The page never finishes loading", "The loop must end when no exercise fits the time left."),
              ("`KeyError: 7`", "The form must allow only 2 to 6 days."),
              ("The same exercise comes every day", "Count in `used` how often each exercise was chosen.")],
    task=["Leave out exercises that do not fit level, equipment or sore areas.", "Fill each workout until the minutes are used.", "Add a warm-up, a cool-down and rest days.", "Show how many exercises fit."],
    done=["No day is longer than the chosen minutes", "Choosing 6 days still gives one rest day"],
    extra="Show the total minutes of the week above the cards.",
    quiz=[("What does & do with two sets?", "It finds the items that are in both sets."),
          ("What happens when no exercise fits?", "All days become rest days and the page explains why."),
          ("Why do we change the main areas each day?", "So one area can rest while another works.")])
