import kit
from text import k

def code(o):
    o = k.ops(o)
    M, V, F = "travel/models.py", "travel/views.py", "travel/forms.py"
    o.append(M, '''

class Trip(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="trips"
    )
    city = models.CharField(max_length=60)
    date = models.DateField()
    start_time = models.TimeField(default=time(9, 0))
    end_time = models.TimeField(default=time(18, 0))
    budget = models.PositiveIntegerField("budget for tickets and travel (Rs)", default=1000)
    interests = models.JSONField(default=list)
    start_lat = models.FloatField("start latitude")
    start_lng = models.FloatField("start longitude")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.city} on {self.date:%d %b %Y}"

    def places(self):
        """Places in this city that match the chosen interests."""
        in_city = Place.objects.visible_to(self.owner).filter(city=self.city)
        return in_city.filter(interest__in=self.interests)
''')
    o.migration("trip")
    kit.add_map(o)
    o.write("travel/services/__init__.py", "")
    o.write("travel/services/maps.py", '''
"""Prepares the data that map.js needs."""


def city_center(places):
    """The average position of all places in the city."""
    count = len(places)
    return [sum(p.lat for p in places) / count, sum(p.lng for p in places) / count]


def place_marker(place, label=""):
    ticket = f"Rs {place.ticket}" if place.ticket else "Free"
    return {
        "lat": place.lat, "lng": place.lng, "label": str(label),
        "title": place.name, "text": f"{place.get_interest_display()} | {ticket}",
    }
''')
    o.replace(F, "import Place\n", "import Interest, Place, Trip\n")
    o.replace(F, "from django import forms\n", "from datetime import datetime\n\nfrom django import forms\n")
    o.replace(F, "from .models", "from django.utils import timezone\n\nfrom .models")
    o.append(F, '''

class TripForm(BootstrapMixin, forms.ModelForm):
    interests = forms.MultipleChoiceField(
        choices=Interest.choices, widget=forms.CheckboxSelectMultiple
    )

    class Meta:
        model = Trip
        fields = ["date", "start_time", "end_time", "budget", "interests",
                  "start_lat", "start_lng"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "start_time": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
            "end_time": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
        }

    def clean_date(self):
        date = self.cleaned_data["date"]
        if date < timezone.localdate():
            raise forms.ValidationError("Please choose today or a later date.")
        return date

    def clean(self):
        data = super().clean()
        start, end = data.get("start_time"), data.get("end_time")
        if start and end:
            day = timezone.localdate()
            hours = (datetime.combine(day, end) - datetime.combine(day, start)).total_seconds() / 3600
            if hours < 2:
                self.add_error("end_time", "Plan at least 2 hours, on the same day.")
        return data
''')
    text = (o.root / F).read_text()
    # keep import groups in the usual order
    text = text.replace("from django import forms\nfrom django.contrib.auth.forms import UserCreationForm\n\nfrom django.utils import timezone\n", "from django import forms\nfrom django.contrib.auth.forms import UserCreationForm\nfrom django.utils import timezone\n")
    (o.root / F).write_text(text)
    o.replace(V, "import PlaceForm, SignUpForm\nfrom .models import Place\n", "import PlaceForm, SignUpForm, TripForm\nfrom .models import Place, Trip\nfrom .services.maps import city_center, place_marker\n")
    o.replace(V, "from django.contrib import messages\n", "from datetime import timedelta\n\nfrom django.contrib import messages\n")
    o.replace(V, "import get_object_or_404, redirect, render\n", "import get_object_or_404, redirect, render\nfrom django.utils import timezone\n")
    o.append(V, '''

@login_required
def trip_create(request):
    visible = Place.objects.visible_to(request.user)
    cities = sorted(set(visible.values_list("city", flat=True)))
    if not cities:
        messages.error(request, "Add a place first.")
        return redirect("place_create")
    city = request.GET.get("city")
    if city not in cities:
        city = cities[0]
    places = list(visible.filter(city=city))
    center = city_center(places)
    form = TripForm(request.POST or None, initial={
        "date": timezone.localdate() + timedelta(days=1),
        "start_lat": round(center[0], 4), "start_lng": round(center[1], 4),
        "interests": ["history", "nature", "food"],
    })
    if request.method == "POST" and form.is_valid():
        trip = form.save(commit=False)
        trip.owner, trip.city = request.user, city
        trip.save()
        return redirect("trip_detail", pk=trip.pk)
    return render(request, "travel/trip_form.html", {
        "form": form, "city": city, "cities": cities, "places": places,
        "map_data": {
            "center": center, "pick": ["id_start_lat", "id_start_lng"],
            "markers": [place_marker(p, n) for n, p in enumerate(places, start=1)],
        },
    })


@login_required
def trip_detail(request, pk):
    trip = get_object_or_404(Trip, pk=pk, owner=request.user)
    context = {"trip": trip, "places": trip.places()}
    return render(request, "travel/trip_detail.html", context)


@login_required
def trip_delete(request, pk):
    trip = get_object_or_404(Trip, pk=pk, owner=request.user)
    if request.method == "POST":
        trip.delete()
        messages.success(request, "Trip deleted.")
        return redirect("trip_create")
    return render(request, "travel/confirm_delete.html", {"object": trip})
''')
    o.replace("travel/urls.py", '''name="place_delete"),
''', '''name="place_delete"),
    path("trips/add/", views.trip_create, name="trip_create"),
    path("trips/<int:pk>/", views.trip_detail, name="trip_detail"),
    path("trips/<int:pk>/delete/", views.trip_delete, name="trip_delete"),
''')
    o.page("trip_form", "Plan a trip", '''
<div class="d-flex flex-wrap justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">Plan a day in {{ city }}</h1>
  <form method="get" class="d-flex gap-2">
    <select class="form-select" name="city" aria-label="City">
      {% for name in cities %}
      <option {% if name == city %}selected{% endif %}>{{ name }}</option>
      {% endfor %}
    </select>
    <button class="btn btn-outline-secondary" type="submit">Change</button>
  </form>
</div>
<div class="row g-4">
  <div class="col-lg-7 order-lg-2">
    {% include "travel/_map.html" %}
    <p class="small text-secondary mt-2">Click the map to choose where your day starts.</p>
    <ol class="small two-columns">
      {% for place in places %}
      <li><a href="{% url 'place_detail' place.pk %}">{{ place.name }}</a> ({{ place.get_interest_display }})</li>
      {% endfor %}
    </ol>
  </div>
  <div class="col-lg-5 order-lg-1">
    <form method="post" class="card card-body" id="trip-form">
      {% csrf_token %}
      {% include "travel/_fields.html" %}
      <button class="btn btn-brand" type="submit">Save trip</button>
    </form>
  </div>
</div>''')
    o.append("travel/static/travel/style.css", "\n.two-columns { columns: 2; }\n")
    o.page("trip_detail", "{{ trip }}", '''
<h1 class="h3">{{ trip }}</h1>
<p class="text-secondary">
  {{ trip.start_time|time:"h:i A" }} to {{ trip.end_time|time:"h:i A" }} | Budget Rs {{ trip.budget }}
</p>
<div class="card card-body">
  <h2 class="h5">Places that match your interests</h2>
  <ul class="mb-0">
    {% for place in places %}
    <li>{{ place.name }} ({{ place.get_interest_display }})</li>
    {% empty %}
    <li>No place matches. Choose more interests.</li>
    {% endfor %}
  </ul>
</div>
<a class="btn btn-outline-danger btn-sm mt-3" href="{% url 'trip_delete' trip.pk %}">Delete trip</a>''')
    o.replace("@T@base.html", '''">Places</a></li>
''', '''">Places</a></li>
          {% if user.is_authenticated %}
          <li class="nav-item"><a class="nav-link" href="{% url 'trip_create' %}">Plan a trip</a></li>
          {% endif %}
''')
    o.replace("travel/admin.py", "import Place\n", "import Place, Trip\n")
    o.append("travel/admin.py", '''

@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = ["city", "date", "budget", "owner"]
''')

LESSON = k.t(dict(
    title="Trip form with a map",
    goal="Take the city, date, time, budget and interests, and let the user choose a start point on a map.",
    outcomes=["Show a free map with Leaflet", "Fill form fields with a map click", "Save a list of interests"],
    analogy="Telling a taxi driver your plan is easier when you point at a map. The form collects the facts and the map lets you point.",
    concepts=[("Leaflet", "A free JavaScript library that shows maps in a web page."),
              ("OpenStreetMap", "A free world map made by volunteers. We must show its name on the map."),
              ("JSONField", "One column that can keep a Python list, such as the interests.")],
    code=[("travel/static/travel/map.js", "const points", 6, "Put pins on the map", ["Every marker in our JSON becomes one pin.", "The popup uses plain text, so user text is safe."]),
          ("travel/static/travel/map.js", "function choose", 6, "A click fills the form", ["`toFixed(4)` keeps four decimal places.", "The old pin is removed before a new one is added."]),
          ("travel/forms.py", "def clean_date", 5, "No trips in the past", ["`localdate()` is today's date in India.", "The error is shown below the date box."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/trips/add/",
    build=["Create the `Trip` model and migrate.", "Set `SECURE_REFERRER_POLICY` so OpenStreetMap accepts our requests.", "Write `map.js` and `_map.html`.", "Create `TripForm` with checkboxes for interests.", "Write the trip views, URLs and templates.", "Click the map and see the numbers change."],
    expected=["A map shows 8 numbered places of the city", "The same places are written in a list below the map", "Saving shows the places that match your interests"],
    mistakes=[("The map is grey, with no streets", "Check your internet. The list still works without the map."),
              ("The map is not visible at all", "The map box needs a height in CSS."),
              ("`Access blocked` on map pictures", "Set `SECURE_REFERRER_POLICY` as shown in settings.")],
    task=["Create a Trip model that belongs to a user.", "Show the places of one city on a Leaflet map.", "Let the user click the map to choose a start point.", "Do not accept a date in the past."],
    done=["Clicking the map changes latitude and longitude", "Another user cannot open your trip"],
    extra="Remember the last city the user planned and open it first next time.",
    quiz=[("Which library draws the map?", "Leaflet."),
          ("Why do we also show the places as a list?", "It works without the map, and also for people who cannot see the map."),
          ("Why must the map box have a height?", "Without a height it is 0 pixels tall and nobody can see it.")]))
