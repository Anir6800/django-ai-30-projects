import kit
from text import k

def code(o):
    o = k.ops(o)
    V, F = "parking/views.py", "parking/forms.py"
    kit.add_map(o)
    o.write("parking/services/__init__.py", "")
    o.write("parking/services/distance.py", kit.DISTANCE)
    o.write("parking/services/nearby.py", '''
"""Finds parking areas near a point on the map."""
from parking.models import ParkingArea

from .distance import distance_km


def find_areas(lat, lng, max_km, vehicle):
    results = []
    for area in ParkingArea.objects.filter(slots__vehicle=vehicle).distinct():
        km = distance_km(lat, lng, area.lat, area.lng)
        if km <= max_km:
            slots = area.slots.filter(vehicle=vehicle).count()
            results.append({"area": area, "km": round(km, 1), "slots": slots})
    return sorted(results, key=lambda result: result["km"])


def results_map(lat, lng, results):
    """One pin for each parking area, with the number of slots."""
    markers = [
        {"lat": result["area"].lat, "lng": result["area"].lng, "label": str(result["slots"]),
         "title": result["area"].name, "text": f"{result['slots']} slots, {result['km']} km away"}
        for result in results
    ]
    return {"center": [lat, lng], "zoom": 13, "markers": markers, "pick": ["id_lat", "id_lng"]}
''')
    o.replace(F, "import ParkingArea\n", "import ParkingArea, Vehicle\n")
    o.append(F, '''

class FindForm(BootstrapMixin, forms.Form):
    vehicle = forms.ChoiceField(choices=Vehicle.choices)
    max_km = forms.TypedChoiceField(
        label="Distance", coerce=int, choices=[(2, "2 km"), (5, "5 km"), (10, "10 km")])
    lat = forms.FloatField(label="Your latitude", min_value=-90, max_value=90)
    lng = forms.FloatField(label="Your longitude", min_value=-180, max_value=180)
''')
    o.replace(V, "import AreaForm, SignUpForm\nfrom .models import ParkingArea\n", '''import AreaForm, FindForm, SignUpForm
from .models import ParkingArea
from .services.nearby import find_areas, results_map

# The first search starts in the middle of the city.
CITY_CENTER = {"lat": 23.03, "lng": 72.578}
''')
    o.append(V, '''

def find(request):
    first = {**CITY_CENTER, "vehicle": "car", "max_km": 5}
    form = FindForm(request.GET if "lat" in request.GET else first)
    results, place = [], CITY_CENTER
    if form.is_valid():
        place = form.cleaned_data
        results = find_areas(place["lat"], place["lng"], place["max_km"], place["vehicle"])
    return render(request, "parking/find.html", {
        "form": form, "results": results,
        "map_data": results_map(place["lat"], place["lng"], results),
    })


def pick_map(form):
    """A map for the area form. A click fills latitude and longitude."""
    center = [CITY_CENTER["lat"], CITY_CENTER["lng"]]
    if form.instance.pk:
        center = [form.instance.lat, form.instance.lng]
    return {"center": center, "zoom": 13, "markers": [], "pick": ["id_lat", "id_lng"]}
''')
    for h in ("Add a parking area", "Edit parking area"):
        o.replace(V, f'"heading": "{h}"}}', f'"heading": "{h}", "map_data": pick_map(form)}}')
    o.replace("@T@form.html", '''    </form>
''', '''    </form>
    {% if map_data %}
    <p class="mt-3 mb-2">Click the map to fill latitude and longitude.</p>
    {% include "parking/_map.html" %}
    {% endif %}
''')
    o.replace("parking/urls.py", '''    path("areas/", views''', '''    path("find/", views.find, name="find"),
    path("areas/", views''')
    o.page("find", "Find parking", '''
<h1 class="h3">Find parking</h1>
<div class="row g-4">
  <div class="col-lg-5">
    <form method="get" class="card card-body two-columns">
      {% include "parking/_fields.html" %}
      <div class="d-flex gap-2">
        <button class="btn btn-brand" type="submit">Search</button>
        <button class="btn btn-outline-secondary" type="button" id="use-my-location">Use my location</button>
      </div>
    </form>
  </div>
  <div class="col-lg-7">
    {% include "parking/_map.html" %}
    <p class="small text-secondary mt-2">
      Click the map to choose your place, then press Search. Numbers show the slots of each area.
    </p>
  </div>
</div>
<h2 class="h5 mt-4">{{ results|length }} parking area{{ results|length|pluralize }} found</h2>
<div class="list-group">
  {% for result in results %}
  <a class="list-group-item list-group-item-action d-flex justify-content-between align-items-center"
     href="{% url 'area_detail' result.area.pk %}">
    <span>
      <strong>{{ result.area.name }}</strong><br>
      <small class="text-secondary">{{ result.area.address }}, {{ result.km }} km away</small>
    </span>
    <span class="text-end">{{ result.slots }} slots<br><small>Rs {{ result.area.price_per_hour }} per hour</small></span>
  </a>
  {% empty %}
  <p>No parking area found. Try a longer distance.</p>
  {% endfor %}
</div>''')
    o.append("parking/static/parking/style.css", """
.two-columns { display: grid; grid-template-columns: 1fr 1fr; gap: 0 1rem; }
.two-columns > .d-flex { grid-column: 1 / -1; }
""")
    o.menu("Parking areas", "find", "Find parking")
    o.replace("@T@home.html", '''href="{% url 'area_list' %}">See parking areas''', '''href="{% url 'find' %}">Find parking''')

LESSON = k.t(dict(
    title="Find parking on a map",
    goal="Let users choose their place on a map and see parking areas sorted by distance.",
    outcomes=["Show a free map with Leaflet", "Calculate distance with the haversine formula", "Build a search form that uses GET"],
    analogy="When you ask a friend where to park, the friend first asks where you are going. The map asks the same question.",
    concepts=[("Leaflet", "A free JavaScript library that shows maps in a web page."),
              ("Haversine", "A formula for the distance between two points on a round Earth."),
              ("Geolocation", "The browser can tell the page where you are, but only if you allow it.")],
    code=[("parking/services/distance.py", "def distance_km", 5, "Distance in km", ["This is a straight line, not a road.", "The real road is usually longer."]),
          ("parking/services/nearby.py", "def find_areas", 8, "Keep only near areas", ["The filter keeps areas that have slots for this vehicle.", "The list is sorted, so the nearest comes first."]),
          ("parking/static/parking/map.js", "function choose", 6, "A click fills the form", ["`toFixed(4)` keeps four decimal places.", "The old pin is removed before a new one is added."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/find/",
    build=["Set `SECURE_REFERRER_POLICY` so OpenStreetMap accepts our requests.", "Write `map.js` and `_map.html`.", "Write `services/distance.py` and `services/nearby.py`.", "Create `FindForm`, the `find` view and its URL.", "Create `find.html` with the form, the map and the list.", "Show the same map under the Add a parking area form."],
    expected=["The map shows one numbered pin for each parking area", "The same areas are in a list below, nearest first", "Clicking the map changes latitude and longitude"],
    mistakes=[("The map is grey, with no streets", "Check your internet. The list and the form still work."),
              ("The map is not visible at all", "The map box needs a height in CSS."),
              ("`Use my location` does nothing", "Browsers allow it only on `127.0.0.1`, `localhost` or HTTPS sites.")],
    task=["Write a function for the distance between two points.", "Create a search form with vehicle, distance and position.", "Show the results on a Leaflet map.", "Show the same results in a list, nearest first."],
    done=["A 2 km search shows fewer areas than 10 km", "Clicking the map and searching changes the order"],
    extra="Add a maximum price to the search form.",
    quiz=[("Which library draws the map?", "Leaflet."),
          ("Why does this form use GET?", "It only reads data, and the search link can be shared."),
          ("Is the distance a road distance?", "No, it is a straight line. The road is usually longer.")]))
