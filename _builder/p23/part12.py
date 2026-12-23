import kit
from text import k

def code(o):
    o = k.ops(o)
    V, F = "services_app/views.py", "services_app/forms.py"
    kit.add_map(o)
    o.write("services_app/services/__init__.py", "")
    o.write("services_app/services/distance.py", kit.DISTANCE)
    o.write("services_app/services/nearby.py", '''
"""Finds providers near a point on the map."""
from services_app.models import Provider

from .distance import distance_km


def find_nearby(lat, lng, max_km, category=""):
    providers = Provider.objects.select_related("area", "owner")
    if category:
        providers = providers.filter(category=category)
    results = []
    for provider in providers:
        km = distance_km(lat, lng, provider.area.lat, provider.area.lng)
        if km <= max_km:
            results.append({"provider": provider, "km": round(km, 1)})
    return sorted(results, key=lambda result: result["km"])


def area_map(lat, lng, results):
    """One pin for each area, with the number of providers there."""
    areas = {}
    for result in results:
        areas.setdefault(result["provider"].area, []).append(result["provider"])
    markers = [
        {"lat": area.lat, "lng": area.lng, "label": str(len(providers)), "title": area.name,
         "text": ", ".join(provider.name for provider in providers)}
        for area, providers in areas.items()
    ]
    return {"center": [lat, lng], "zoom": 12, "markers": markers, "pick": ["id_lat", "id_lng"]}
''')
    o.replace(F, "import Provider\n", "import Category, Provider\n")
    o.append(F, '''

class NearbyForm(BootstrapMixin, forms.Form):
    category = forms.ChoiceField(
        label="Service", required=False, choices=[("", "All services"), *Category.choices])
    max_km = forms.TypedChoiceField(
        label="Distance", coerce=int, choices=[(5, "5 km"), (10, "10 km"), (25, "25 km")])
    lat = forms.FloatField(label="Your latitude", min_value=-90, max_value=90)
    lng = forms.FloatField(label="Your longitude", min_value=-180, max_value=180)
''')
    o.replace(V, "import ProviderForm, SignUpForm\nfrom .models import Provider\n", "import NearbyForm, ProviderForm, SignUpForm\nfrom .models import Provider\nfrom .services.nearby import area_map, find_nearby\n\n# The first search starts in the middle of the city.\nCITY_CENTER = {\"lat\": 23.03, \"lng\": 72.578, \"max_km\": 10}\n")
    o.append(V, '''

def nearby(request):
    form = NearbyForm(request.GET if "lat" in request.GET else CITY_CENTER)
    results, center = [], CITY_CENTER
    if form.is_valid():
        center = form.cleaned_data
        results = find_nearby(**center)
    return render(request, "services_app/nearby.html", {
        "form": form, "results": results,
        "map_data": area_map(center["lat"], center["lng"], results),
    })
''')
    o.replace("services_app/urls.py", '''    path("providers/", views''', '''    path("nearby/", views.nearby, name="nearby"),
    path("providers/", views''')
    o.page("nearby", "Near me", '''
<h1 class="h3">Services near me</h1>
<div class="row g-4">
  <div class="col-lg-5">
    <form method="get" class="card card-body">
      {% include "services_app/_fields.html" %}
      <div class="d-flex gap-2">
        <button class="btn btn-brand" type="submit">Search</button>
        <button class="btn btn-outline-secondary" type="button" id="use-my-location">Use my location</button>
      </div>
    </form>
  </div>
  <div class="col-lg-7">
    {% include "services_app/_map.html" %}
    <p class="small text-secondary mt-2">
      Click the map to choose your place, then press Search. Numbers show how many providers
      work in an area. Pins are area centres, not homes.
    </p>
  </div>
</div>
<h2 class="h5 mt-4">{{ results|length }} provider{{ results|length|pluralize }} found</h2>
<div class="list-group">
  {% for result in results %}
  <a class="list-group-item list-group-item-action d-flex justify-content-between align-items-center"
     href="{% url 'provider_detail' result.provider.pk %}">
    <span>
      <strong>{{ result.provider.name }}</strong><br>
      <small class="text-secondary">{{ result.provider.get_category_display }}, {{ result.provider.area.name }}</small>
    </span>
    <span class="text-end">{{ result.km }} km<br><small>Rs {{ result.provider.rate }} per hour</small></span>
  </a>
  {% empty %}
  <p>No provider found. Try a longer distance or another service.</p>
  {% endfor %}
</div>''')
    o.menu("Providers", "nearby", "Near me")
    o.replace("@T@home.html", '''href="{% url 'provider_list' %}">See providers''', '''href="{% url 'nearby' %}">Search near me''')

LESSON = k.t(dict(
    title="Near me: search on a map",
    goal="Let users choose their place on a map and see providers sorted by distance.",
    outcomes=["Show a free map with Leaflet", "Calculate distance with the haversine formula", "Build a search form that uses GET"],
    analogy="When you ask a friend for a good electrician, the friend first asks where you live. The map asks the same question.",
    concepts=[("Leaflet", "A free JavaScript library that shows maps in a web page."),
              ("Haversine", "A formula for the distance between two points on a round Earth."),
              ("Geolocation", "The browser can tell the page where you are, but only if you allow it.")],
    code=[("services_app/services/distance.py", "def distance_km", 5, "Distance in km", ["This is a straight line, not a road.", "The real road is usually longer."]),
          ("services_app/services/nearby.py", "def find_nearby", 10, "Keep only near providers", ["We measure to the centre of the provider's area.", "The list is sorted, so the nearest comes first."]),
          ("services_app/static/services_app/map.js", "function choose", 6, "A click fills the form", ["`toFixed(4)` keeps four decimal places.", "The old pin is removed before a new one is added."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/nearby/",
    build=["Set `SECURE_REFERRER_POLICY` so OpenStreetMap accepts our requests.", "Write `map.js` and `_map.html`.", "Write `services/distance.py` and `services/nearby.py`.", "Create `NearbyForm`, the `nearby` view and its URL.", "Create `nearby.html` with the form, the map and the list.", "Click the map and search again."],
    expected=["The map shows how many providers work in each area", "The same providers are in a list below, nearest first", "Clicking the map changes latitude and longitude"],
    mistakes=[("The map is grey, with no streets", "Check your internet. The list and the form still work."),
              ("The map is not visible at all", "The map box needs a height in CSS."),
              ("`Use my location` does nothing", "Browsers allow it only on `127.0.0.1`, `localhost` or HTTPS sites.")],
    task=["Write a function for the distance between two points.", "Create a search form with service, distance and position.", "Show the results on a Leaflet map.", "Show the same results in a list, nearest first."],
    done=["A 5 km search shows fewer providers than 25 km", "Clicking the map and searching changes the order"],
    extra="Add a maximum price to the search form.",
    quiz=[("Which library draws the map?", "Leaflet."),
          ("Why does this form use GET?", "It only reads data, and the search link can be shared."),
          ("Why do we use area centres?", "A provider's home position is private.")]))
