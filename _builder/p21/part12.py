import kit
from text import k

def code(o):
    o = k.ops(o)
    M, V, F = "donors/models.py", "donors/views.py", "donors/forms.py"
    o.append(M, '''

class Need(models.Model):
    """Blood needed for a patient at a hospital."""
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="needs"
    )
    blood_group = models.CharField("patient's blood group", max_length=3, choices=BloodGroup.choices)
    units = models.PositiveSmallIntegerField(default=1, help_text="1 unit is one bag of blood")
    hospital = models.CharField(max_length=100)
    lat = models.FloatField("hospital latitude")
    lng = models.FloatField("hospital longitude")
    needed_by = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.blood_group} blood at {self.hospital}"
''')
    o.migration("need")
    kit.add_map(o)
    o.replace(F, "import Donor\n", "import Donor, Need\n")
    o.append(F, '''

class NeedForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Need
        fields = ["blood_group", "units", "hospital", "needed_by", "lat", "lng"]
        widgets = {"needed_by": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")}

    def clean_units(self):
        units = self.cleaned_data["units"]
        if not 1 <= units <= 10:
            raise forms.ValidationError("Please enter 1 to 10 units.")
        return units

    def clean_needed_by(self):
        day = self.cleaned_data["needed_by"]
        if day < timezone.localdate():
            raise forms.ValidationError("Please choose today or a later date.")
        return day

    def clean(self):
        data = super().clean()
        if abs(data.get("lat") or 0) > 90 or abs(data.get("lng") or 0) > 180:
            raise forms.ValidationError("This position is not on the map.")
        return data
''')
    o.replace(V, "import DonorForm, SignUpForm\nfrom .models import Donor\n", "import DonorForm, NeedForm, SignUpForm\nfrom .models import Area, Donor, Need\n")
    o.replace(V, "import get_object_or_404, redirect, render\n", "import get_object_or_404, redirect, render\nfrom django.utils import timezone\n")
    o.append(V, '''

@login_required
def need_list(request):
    return render(request, "donors/need_list.html", {"needs": request.user.needs.all()})


@login_required
def need_create(request):
    form = NeedForm(request.POST or None, initial={"needed_by": timezone.localdate()})
    if request.method == "POST" and form.is_valid():
        need = form.save(commit=False)
        need.owner = request.user
        need.save()
        return redirect("need_detail", pk=need.pk)
    areas = Area.objects.all()
    return render(request, "donors/need_form.html", {
        "form": form, "areas": areas,
        "map_data": {
            "center": [23.05, 72.56], "zoom": 11, "pick": ["id_lat", "id_lng"],
            "markers": [
                {"lat": area.lat, "lng": area.lng, "kind": "soft", "label": str(number),
                 "title": area.name, "text": area.city}
                for number, area in enumerate(areas, start=1)
            ],
        },
    })


@login_required
def need_detail(request, pk):
    need = get_object_or_404(Need, pk=pk, owner=request.user)
    return render(request, "donors/need_detail.html", {"need": need})


@login_required
def need_delete(request, pk):
    need = get_object_or_404(Need, pk=pk, owner=request.user)
    if request.method == "POST":
        need.delete()
        messages.success(request, "Need deleted.")
        return redirect("need_list")
    return render(request, "donors/confirm_delete.html", {"object": need})
''')
    o.replace("donors/urls.py", '''name="donor_delete"),
''', '''name="donor_delete"),
    path("needs/", views.need_list, name="need_list"),
    path("needs/add/", views.need_create, name="need_create"),
    path("needs/<int:pk>/", views.need_detail, name="need_detail"),
    path("needs/<int:pk>/delete/", views.need_delete, name="need_delete"),
''')
    o.page("need_list", "Blood needs", '''
<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">My blood needs</h1>
  <a class="btn btn-brand" href="{% url 'need_create' %}">Add a need</a>
</div>
{% include "donors/_emergency.html" %}
<div class="list-group">
  {% for need in needs %}
  <a class="list-group-item list-group-item-action d-flex justify-content-between"
     href="{% url 'need_detail' need.pk %}">
    <span><strong>{{ need.blood_group }}</strong> at {{ need.hospital }}</span>
    <small class="text-secondary">by {{ need.needed_by|date:"d M Y" }}</small>
  </a>
  {% empty %}
  <p>You have not added a need yet.</p>
  {% endfor %}
</div>''')
    o.page("need_form", "Add a need", '''
<h1 class="h3">Who needs blood?</h1>
{% include "donors/_emergency.html" %}
<div class="row g-4">
  <div class="col-lg-7 order-lg-2">
    {% include "donors/_map.html" %}
    <div class="d-flex justify-content-between align-items-center my-2">
      <span class="small text-secondary">Click the map where the hospital is.</span>
      <button class="btn btn-outline-secondary btn-sm" type="button" id="use-my-location">Use my location</button>
    </div>
    <p class="small mb-1">Areas on the map (centre points only):</p>
    <ol class="small two-columns">
      {% for area in areas %}<li>{{ area }}</li>{% endfor %}
    </ol>
  </div>
  <div class="col-lg-5 order-lg-1">
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "donors/_fields.html" %}
      <button class="btn btn-brand" type="submit">Find donors</button>
    </form>
  </div>
</div>''')
    o.append("donors/static/donors/style.css", "\n.two-columns { columns: 2; }\n")
    o.page("need_detail", "{{ need }}", '''
<a href="{% url 'need_list' %}">Back to my needs</a>
<h1 class="h3 mt-2">{{ need }}</h1>
<p class="text-secondary">{{ need.units }} unit{{ need.units|pluralize }}, needed by {{ need.needed_by|date:"d M Y" }}</p>
{% include "donors/_emergency.html" %}
<a class="btn btn-outline-danger btn-sm mt-3" href="{% url 'need_delete' need.pk %}">Delete need</a>''')
    o.replace("@T@base.html", '''">Donors</a></li>
''', '''">Donors</a></li>
          {% if user.is_authenticated %}
          <li class="nav-item"><a class="nav-link" href="{% url 'need_list' %}">Blood needs</a></li>
          {% endif %}
''')
    o.replace("donors/admin.py", "import Area, Donor\n", "import Area, Donor, Need\n")
    o.append("donors/admin.py", '''

@admin.register(Need)
class NeedAdmin(admin.ModelAdmin):
    list_display = ["blood_group", "units", "hospital", "needed_by", "owner"]
''')

LESSON = k.t(dict(
    title="Blood need form with a map",
    goal="Take the blood group, date and hospital, and choose the hospital's position on a map.",
    outcomes=["Show a free map with Leaflet", "Fill form fields with a map click", "Ask the browser for the current location"],
    analogy="Telling an auto driver the address is slow. Pointing at the place on a map is quick and clear.",
    concepts=[("Leaflet", "A free JavaScript library that shows maps in a web page."),
              ("OpenStreetMap", "A free world map made by volunteers. We must show its name on the map."),
              ("Geolocation", "The browser can tell the page where you are, but only if you allow it.")],
    code=[("donors/static/donors/map.js", "function choose", 6, "A click fills the form", ["`toFixed(4)` keeps four decimal places.", "The old pin is removed before a new one is added."]),
          ("donors/views.py", '"markers": [', 5, "Prepare the pins in Python", ["Each area becomes one dictionary.", "`json_script` sends this list safely to JavaScript.", "We send area centres, never the place of one donor."]),
          ("donors/forms.py", "def clean_needed_by", 5, "No dates in the past", ["`localdate()` is today's date in India.", "The error is shown below the date box."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/needs/add/",
    build=["Create the `Need` model and migrate.", "Set `SECURE_REFERRER_POLICY` so OpenStreetMap accepts our requests.", "Write `map.js` and `_map.html`.", "Create `NeedForm` with its checks.", "Write the need views, URLs and templates.", "Click the map and see the numbers change."],
    expected=["A map shows 8 numbered areas", "The same areas are written in a list below the map", "Clicking the map fills latitude and longitude"],
    mistakes=[("The map is grey, with no streets", "Check your internet. The list and the form still work."),
              ("The map is not visible at all", "The map box needs a height in CSS."),
              ("`Use my location` does nothing", "Browsers allow it only on `127.0.0.1`, `localhost` or HTTPS sites.")],
    task=["Create a Need model that belongs to a user.", "Show all areas on a Leaflet map.", "Let the user click the map to choose the hospital.", "Do not accept a date in the past."],
    done=["Clicking the map changes latitude and longitude", "Another user cannot open your need"],
    extra="Add a list of three hospitals. Choosing one fills the position.",
    quiz=[("Which library draws the map?", "Leaflet."),
          ("Why do we show area centres and not homes?", "A home position is private. The area is enough to know the distance."),
          ("Can a page read your location without asking?", "No. The browser asks you first.")]))
