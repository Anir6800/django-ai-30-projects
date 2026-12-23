import kit
from text import k

def code(o):
    o = k.ops(o)
    V = "travel/views.py"
    o.write("travel/services/distance.py", kit.DISTANCE)
    o.write("travel/services/planner.py", '''
"""Builds a day plan: always go to the place you can start visiting first."""
from .distance import distance_km

SPEED_KMPH = 20  # normal city traffic
FARE_PER_KM = 15  # a simple auto-rickshaw estimate in rupees


def to_minutes(clock):
    return clock.hour * 60 + clock.minute


def to_text(minutes):
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def visit(place, here, now):
    """What happens if we go from here to this place now?"""
    km = distance_km(here[0], here[1], place.lat, place.lng)
    arrive = now + round(km / SPEED_KMPH * 60)
    enter = max(arrive, to_minutes(place.opens))  # wait if it is still closed
    fare = round(km * FARE_PER_KM)
    return {"place": place, "km": km, "arrive": arrive, "enter": enter,
            "leave": enter + place.visit_minutes, "fare": fare, "cost": fare + place.ticket}


def problem(stop, money, end):
    """Returns the reason why a stop is not possible, or an empty text."""
    if stop["leave"] > to_minutes(stop["place"].closes):
        return "It closes before you can finish the visit"
    if stop["leave"] > end:
        return "Not enough time left"
    if stop["cost"] > money:
        return "Not enough money left"
    return ""


def plan_day(places, start, budget, start_time, end_time):
    here, now, money, end = start, to_minutes(start_time), budget, to_minutes(end_time)
    left, stops = list(places), []
    while True:
        options = [visit(place, here, now) for place in left]
        possible = [stop for stop in options if not problem(stop, money, end)]
        if not possible:
            break
        best = min(possible, key=lambda stop: (stop["enter"], stop["km"]))
        stops.append(best)
        left.remove(best["place"])
        here, now = (best["place"].lat, best["place"].lng), best["leave"]
        money -= best["cost"]
    return summary(stops, options, money, budget, end)


def summary(stops, not_visited, money, budget, end):
    return {
        "stops": [describe(stop) for stop in stops],
        "skipped": [{"name": stop["place"].name, "reason": problem(stop, money, end)}
                    for stop in not_visited],
        "total_cost": budget - money,
        "total_km": round(sum(stop["km"] for stop in stops), 1),
    }


def describe(stop):
    """Plain numbers and text, ready for a page, a map or JSON."""
    place = stop["place"]
    return {
        "name": place.name, "interest": place.get_interest_display(),
        "lat": place.lat, "lng": place.lng, "km": round(stop["km"], 1),
        "enter": to_text(stop["enter"]), "leave": to_text(stop["leave"]),
        "wait": stop["enter"] - stop["arrive"], "ticket": place.ticket, "fare": stop["fare"],
    }


def plan_trip(trip):
    start = (trip.start_lat, trip.start_lng)
    return plan_day(trip.places(), start, trip.budget, trip.start_time, trip.end_time)
''')
    o.append("travel/services/maps.py", '''

def route_map(trip, stops):
    """The start point and all stops in order, joined by a line."""
    start = {"lat": trip.start_lat, "lng": trip.start_lng, "label": "Start",
             "kind": "me", "title": "Start of your day", "text": ""}
    markers = [start]
    for number, stop in enumerate(stops, start=1):
        markers.append({"lat": stop["lat"], "lng": stop["lng"], "label": str(number),
                        "title": stop["name"], "text": f"{stop['enter']} to {stop['leave']}"})
    return {"center": [trip.start_lat, trip.start_lng], "markers": markers, "line": True}
''')
    o.replace(V, "import city_center, place_marker\n", "import city_center, place_marker, route_map\nfrom .services.planner import plan_trip\n")
    o.replace(V, '''    context = {"trip": trip, "places": trip.places()}
''', '''    context = {"trip": trip, "places": trip.places()}
    if request.method == "POST":
        plan = plan_trip(trip)
        context["result"] = plan
        context["map_data"] = route_map(trip, plan["stops"])
''')
    o.replace("@T@trip_detail.html", '''<div class="card card-body">
  <h2 class="h5">Places that''', '''{% if result %}
  {% include "travel/_plan.html" %}
{% else %}
<form method="post" class="mb-3">
  {% csrf_token %}
  <button class="btn btn-brand" type="submit">Make my plan</button>
</form>
{% endif %}
<div class="card card-body mt-3">
  <h2 class="h5">Places that''')
    o.write("@T@_plan.html", '''
<div class="row g-3">
  <div class="col-lg-6">
    <div class="card card-body h-100">
      <p class="mb-2">
        <strong>{{ result.stops|length }} stops</strong> | Rs {{ result.total_cost }} of Rs {{ trip.budget }}
        | {{ result.total_km }} km
      </p>
      <ol class="timeline">
        {% for stop in result.stops %}
        <li>
          <strong>{{ stop.enter }} to {{ stop.leave }}: {{ stop.name }}</strong>
          <div class="small text-secondary">
            {{ stop.km }} km, travel Rs {{ stop.fare }}, ticket Rs {{ stop.ticket }}
            {% if stop.wait %}, wait {{ stop.wait }} minutes{% endif %}
          </div>
        </li>
        {% empty %}
        <li>No place fits. Try more time, more money or more interests.</li>
        {% endfor %}
      </ol>
      {% if result.skipped %}
      <h3 class="h6">Not in the plan</h3>
      <ul class="small mb-0">
        {% for place in result.skipped %}<li>{{ place.name }}: {{ place.reason }}</li>{% endfor %}
      </ul>
      {% endif %}
    </div>
  </div>
  <div class="col-lg-6">
    {% include "travel/_map.html" %}
    <p class="small text-secondary mt-2">
      Lines are straight, and travel time and fare are estimates. Check timings before you go.
    </p>
  </div>
</div>
''')
    o.append("travel/static/travel/style.css", "\n.timeline li { margin-bottom: .6rem; }\n")

LESSON = k.t(dict(
    title="Main logic: build the day plan",
    goal="Plan a good order of places in plain Python, within the time, budget and opening hours.",
    outcomes=["Calculate distance between two points", "Use a greedy algorithm", "Explain why a place was left out"],
    analogy="Think of eating at a food fair. You walk to the nearest free stall, eat, look around again, and stop when your money or time is over.",
    concepts=[("Greedy algorithm", "At every step, take the choice that looks best right now."),
              ("Haversine", "A formula for the distance between two points on a round Earth."),
              ("Constraint", "A limit we must not break: closing time, end time and money.")],
    code=[("travel/services/planner.py", "    while True:", 12, "The greedy loop", ["Try every place that is left.", "Keep only the possible ones.", "Choose the one we can enter first, then repeat."]),
          ("travel/services/planner.py", "def problem", 9, "Check the three limits", ["Each limit has its own message.", "The page shows this reason to the user."]),
          ("travel/services/distance.py", "def distance_km", 5, "Distance in km", ["This is a straight line, not a road.", "The real road is usually longer."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/trips/add/",
    build=["Write `services/distance.py`.", "Write `visit`, `problem` and `plan_day` in `services/planner.py`.", "Call `plan_trip` when the button is pressed.", "Create `_plan.html` with the list and the map.", "Change the budget and see how the plan changes."],
    expected=["The plan shows each stop with start and end time", "The map joins the stops in order", "Places that do not fit are listed with a reason"],
    mistakes=[("The loop never ends", "Remove the chosen place from `left` in every round."),
              ("The plan is empty", "Choose more interests or a longer day."),
              ("A stop starts before the place opens", "Use `max(arrive, opens)` to wait at the gate.")],
    task=["Write a function for the distance between two points.", "Write a function that checks closing time, end time and money.", "Repeat: choose the place you can enter first.", "Show the stops, the total cost and the skipped places."],
    done=["The total cost is never more than the budget", "The plan changes when you change the end time"],
    extra="Add a 45-minute lunch break after 1 PM.",
    quiz=[("What is a greedy algorithm?", "It takes the best-looking choice at each step."),
          ("Does it always give the best possible day?", "No. It is fast and good, but another order may fit one more place."),
          ("Travel is 10 km at 20 km per hour. How many minutes?", "30 minutes.")]))
