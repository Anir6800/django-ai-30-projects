"""The look of Project 8: a boarding pass and an airport board. build.py calls apply(n, o) after the code of part n."""
import aikit

T = "travel/templates/travel/"
CSS = "travel/static/travel/style.css"

STYLE = '''
/* The app looks like an airport: a black board for the menu and tickets for everything else. */
:root {
  --brand: #0b5cab;
  --brand-dark: #0a2540;
  --soft: #e3f1fb;
  --sun: #ffd23f;
  --sky: #bfe0f5;
}

body {
  min-height: 100vh;
  background: linear-gradient(var(--sky), #f3faff 32rem) no-repeat #f3faff;
  color: #12263a;
  font-family: "Barlow", sans-serif;
  font-size: 1.05rem;
}

h1, h2, h3, h4 { font-family: "Barlow Condensed", sans-serif; font-weight: 700; text-transform: uppercase; }

/* The departure board */
.navbar { background: #111; border-bottom: 5px solid var(--sun); font-family: "Space Mono", monospace; }
.navbar .navbar-brand { color: var(--sun); text-transform: uppercase; }
.navbar .navbar-brand::before { content: "\\2708  "; }
.navbar .nav-link { color: #f5f5f5; text-transform: uppercase; font-size: .85rem; }
.navbar .nav-link:hover { background: var(--sun); color: #111; }

.btn-brand { background: var(--brand); color: white; font-weight: 600; }
.btn-brand:hover { background: var(--brand-dark); color: white; }

/* A ticket: the right part (stub) has a dashed line to tear */
.ticket { display: flex; border-radius: 1rem; background: white; box-shadow: 0 12px 30px rgb(11 60 110 / 20%); }
.ticket-main { flex: 1; padding: 2rem; }
.ticket-stub {
  position: relative; width: 15rem; padding: 2rem 1.5rem; border-left: 3px dashed #9db7cc;
  border-radius: 0 1rem 1rem 0; background: var(--brand); color: white;
}
/* Two half circles that look like holes in the paper */
.ticket-stub::before, .ticket-stub::after {
  content: ""; position: absolute; left: -.95rem; width: 1.75rem; height: 1.75rem;
  border-radius: 50%; background: #d3eaf8;
}
.ticket-stub::before { top: -.9rem; }
.ticket-stub::after { bottom: -.9rem; }
.ticket small { display: block; font-size: .75rem; text-transform: uppercase; letter-spacing: .05em; }
.ticket-stub strong, .time { font-family: "Space Mono", monospace; }
.barcode { height: 3rem; margin-top: 1rem; background: repeating-linear-gradient(90deg, white 0 3px, transparent 3px 5px, white 5px 6px, transparent 6px 11px); }

.card { border: 0; border-top: 6px solid var(--brand); border-radius: .3rem .3rem 1rem 1rem; box-shadow: 0 4px 14px rgb(11 60 110 / 12%); }

@media (max-width: 767px) {
  .ticket { flex-direction: column; }
  .ticket-stub { width: auto; border-left: 0; border-top: 3px dashed #9db7cc; border-radius: 0 0 1rem 1rem; }
  .ticket-stub::before, .ticket-stub::after { display: none; }
}
'''
HOME_CSS = '''
/* Three steps on one flight route */
.route { display: flex; margin: 3rem 0 1rem; padding: 0; list-style: none; }
.route li { position: relative; flex: 1; padding: 1.8rem 1rem 0; border-top: 3px dashed var(--brand); }
.route li::before {
  content: ""; position: absolute; top: -.85rem; left: 1rem; width: 1.5rem; height: 1.5rem;
  border: 5px solid var(--brand); border-radius: 50%; background: white;
}
.route li:last-child::before { background: var(--sun); }
@media (max-width: 767px) { .route { flex-direction: column; gap: 1.5rem; } }
'''
FONTS = "".join(f'  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/{f}.css">\n' for f in
                ["barlow@5/400", "barlow@5/600", "barlow-condensed@5/700", "space-mono@5/400"])
HOME = '''
{% extends "travel/base.html" %}

{% block content %}
<section class="ticket mt-3">
  <div class="ticket-main">
    <small>Day pass</small>
    <h1 class="display-4 mb-2">Plan a full day trip in one minute</h1>
    <p class="lead">Tell us your city, time and budget, and get a day plan with a map.</p>
    <a class="btn btn-brand btn-lg" href="{% url 'about' %}">How it works</a>
  </div>
  <div class="ticket-stub">
    <small>From</small><strong>Your home</strong>
    <small class="mt-2">To</small><strong>Any city</strong>
    <small class="mt-2">Boarding</small><strong>09:00</strong>
    <div class="barcode" aria-hidden="true"></div>
  </div>
</section>

<ol class="route">
  {% for step in steps %}
  <li>
    <h2 class="h4">{{ step.title }}</h2>
    <p class="mb-0">{{ step.text }}</p>
  </li>
  {% endfor %}
</ol>
{% endblock %}
'''

PLAN_CSS = '''
/* The day as a route line: one dot for each stop */
.timeline { margin: 0; padding: 0 0 0 1.4rem; list-style: none; counter-reset: stop; }
.timeline li { position: relative; padding: 0 0 1.3rem 1.8rem; border-left: 3px dashed var(--brand); counter-increment: stop; }
.timeline li:last-child { border-color: transparent; padding-bottom: 0; }
.timeline li::before {
  content: counter(stop); position: absolute; left: -1.05rem; top: 0; width: 2rem; height: 2rem;
  border-radius: 50%; background: var(--brand); color: white; font-weight: 600; line-height: 2rem; text-align: center;
}
.time { color: var(--brand); }
'''


def plan(ai):
    """The result page. Part 13 has no AI yet, so the AI pieces are added in part 14."""
    lab = "\n      " + aikit.label("result.source") if ai else ""
    why = "\n          {% if stop.why %}<div>{{ stop.why }}</div>{% endif %}" if ai else ""
    return '''
<section class="ticket mb-4">
  <div class="ticket-main">
    <small>Day pass</small>
    <h2 class="display-6 mb-3">{{ trip.city }}</h2>
    <div class="row row-cols-auto g-4">
      <div class="col"><small>Date</small><span class="time fs-5">{{ trip.date|date:"d M Y" }}</span></div>
      <div class="col"><small>Start</small><span class="time fs-5">{{ trip.start_time|time:"H:i" }}</span></div>
      <div class="col"><small>End</small><span class="time fs-5">{{ trip.end_time|time:"H:i" }}</span></div>
      <div class="col"><small>Distance</small><span class="time fs-5">{{ result.total_km }} km</span></div>
    </div>
  </div>
  <div class="ticket-stub">
    <strong class="fs-4">{{ result.stops|length }} stops</strong>
    <small class="mt-2">Cost</small>Rs {{ result.total_cost }} of Rs {{ trip.budget }}
    <div class="barcode" aria-hidden="true"></div>
  </div>
</section>
<div class="row g-4">
  <div class="col-lg-6">
    <div class="card card-body h-100">
      <h3 class="h5 mb-3 d-flex justify-content-between">Your route''' + lab + '''</h3>
      <ol class="timeline">
        {% for stop in result.stops %}
        <li>
          <span class="time">{{ stop.enter }} - {{ stop.leave }}</span>
          <h4 class="h6 mb-0">{{ stop.name }}</h4>''' + why + '''
          <div class="small text-secondary">
            {{ stop.km }} km, travel Rs {{ stop.fare }}, ticket Rs {{ stop.ticket }}
            {% if stop.wait %}, wait {{ stop.wait }} minutes{% endif %}
          </div>
        </li>
        {% empty %}
        <li>No place fits. Try more time, more money or more interests.</li>
        {% endfor %}
      </ol>
    </div>
  </div>
  <div class="col-lg-6">
    {% include "travel/_map.html" %}
    <p class="small text-secondary mt-2">
      Lines are straight, and travel time and fare are estimates. Check timings before you go.
    </p>
    {% if result.skipped %}
    <h3 class="h6">Not in the plan</h3>
    <ul class="small">
      {% for place in result.skipped %}<li>{{ place.name }}: {{ place.reason }}</li>{% endfor %}
    </ul>
    {% endif %}
  </div>
</div>
''' + ('''<section class="card card-body mt-4">
  <h3 class="h5">Travel tips</h3>
  <ul class="mb-0">
    {% for tip in result.tips.splitlines %}<li>{{ tip }}</li>{% endfor %}
  </ul>
</section>
''' if ai else "")


def apply(n, o):
    if n == 4:
        o.write(CSS, STYLE + HOME_CSS)
        o.replace(T + "base.html", '  <link rel="stylesheet" href="{% static \'travel/style.css\' %}">\n', FONTS + '  <link rel="stylesheet" href="{% static \'travel/style.css\' %}">\n')
        o.write(T + "home.html", HOME)
    if n == 13:
        o.write(T + "_plan.html", plan(False))
        o.replace(CSS, ".timeline li { margin-bottom: .6rem; }\n", PLAN_CSS.lstrip("\n"))
    if n == 14:
        aikit.wait(o, "travel")
        o.write(T + "_plan.html", plan(True))
        o.replace(T + "trip_detail.html", '<form method="post" class="mb-3">', '<form method="post" class="mb-3" data-wait="Planning your day...">')
        # The demo tips had a heading line. The page now has its own heading.
        o.replace("travel/services/ai.py", '    tips = [f"Tips for your day in {city}:", f"Start on time, because {stops[0][\'name\']} is your first stop."]\n',
                  '    tips = [f"Start on time, because {stops[0][\'name\']} is your first stop in {city}."]\n')
    if n == 15:
        o.replace(T + "plan_detail.html", '{% include "travel/_plan.html" %}\n', '''{% include "travel/_plan.html" %}
<form method="post" action="{% url 'trip_detail' trip.pk %}" class="d-inline" data-wait="Planning your day...">
  {% csrf_token %}
  <button class="btn btn-brand btn-sm mt-3" type="submit">Make a new plan</button>
</form>
''')


LESSONS = {
    4: dict(
        outcomes=["Store CSS as a static file", "Load it in the base template", "Design a boarding pass and a route line"],
        goal="Add your own CSS file and make the app look like an airport with a boarding pass.",
        code=[("travel/static/travel/style.css", ":root", 7, "Our colours", ["Colours are saved once in `:root`.", "Use them anywhere with `var(--brand)`."]),
              ("travel/static/travel/style.css", ".ticket-stub {", 11, "The ticket", ["A dashed line shows where to tear the ticket.", "`::before` and `::after` draw two round holes without extra HTML."]),
              ("travel/templates/travel/home.html", '<ol class="route">', 8, "Steps on a flight route", ["The loop makes one stop for each step.", "CSS draws the dashed line and the circles."])],
        build=["Create `travel/static/travel/style.css`.", "Add `{% load static %}` at the top of `base.html`.", "Link the fonts and your CSS after the Bootstrap link.", "Style the menu like a black airport board.", "Redesign `home.html` with a boarding pass and a route line."],
        expected=["The menu looks like a black airport board with a yellow line", "The headline is on a boarding pass with a blue stub", "Three steps are on one dashed route line"],
        task=["Create a CSS file inside the app's static folder.", "Load it in the base template.", "Design a boarding pass with a stub and a barcode.", "Show the three steps on one route line."],
        done=["Your own colours and fonts are visible", "On a small mobile screen, the stub moves below the ticket"]),
}
