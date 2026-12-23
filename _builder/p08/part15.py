import kit
from text import k

def code(o):
    o = k.ops(o)
    V = "travel/views.py"
    o.append("travel/models.py", '''

class Plan(models.Model):
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name="plans")
    stops = models.JSONField(default=list)
    skipped = models.JSONField(default=list)
    total_cost = models.PositiveIntegerField(default=0)
    total_km = models.FloatField(default=0)
    tips = models.TextField(blank=True)
    tips_source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Plan for {self.trip}"
''')
    o.migration("plan")
    o.write("travel/services/planning.py", '''
"""Makes one full plan and saves it."""
from travel.models import Plan

from .ai import get_tips
from .planner import plan_trip


def save_plan(trip):
    result = plan_trip(trip)
    tips, source = get_tips(trip.city, result["stops"])
    return Plan.objects.create(trip=trip, tips=tips, tips_source=source, **result)
''')
    o.replace(V, "import Place, Trip\nfrom .services.ai import get_tips\n", "import Place, Plan, Trip\n")
    o.replace(V, "from .services.planner import plan_trip\n", "from .services.planning import save_plan\n")
    o.replace(V, '''    context = {"trip": trip, "places": trip.places()}
    if request.method == "POST":
        plan = plan_trip(trip)
        tips, source = get_tips(trip.city, plan["stops"])
        context["result"] = {**plan, "tips": tips, "tips_source": source}
        context["map_data"] = route_map(trip, plan["stops"])
    return render(request, "travel/trip_detail.html", context)
''', '''    if request.method == "POST":
        plan = save_plan(trip)
        return redirect("plan_detail", pk=plan.pk)
    context = {"trip": trip, "places": trip.places()}
    return render(request, "travel/trip_detail.html", context)
''')
    o.append(V, '''

@login_required
def plan_list(request):
    plans = Plan.objects.filter(trip__owner=request.user).select_related("trip")
    return render(request, "travel/plan_list.html", {"plans": plans})


@login_required
def plan_detail(request, pk):
    plan = get_object_or_404(Plan, pk=pk, trip__owner=request.user)
    return render(request, "travel/plan_detail.html", {
        "result": plan, "trip": plan.trip, "map_data": route_map(plan.trip, plan.stops),
    })


@login_required
def plan_delete(request, pk):
    plan = get_object_or_404(Plan, pk=pk, trip__owner=request.user)
    if request.method == "POST":
        plan.delete()
        messages.success(request, "Plan deleted.")
        return redirect("plan_list")
    return render(request, "travel/confirm_delete.html", {"object": plan})
''')
    o.replace("travel/urls.py", '''name="trip_delete"),
''', '''name="trip_delete"),
    path("plans/", views.plan_list, name="plan_list"),
    path("plans/<int:pk>/", views.plan_detail, name="plan_detail"),
    path("plans/<int:pk>/delete/", views.plan_delete, name="plan_delete"),
''')
    o.replace("@T@trip_detail.html", '''{% if result %}
  {% include "travel/_plan.html" %}
{% else %}
<form''', "<form")
    o.replace("@T@trip_detail.html", '''</form>
{% endif %}
''', "</form>\n")
    o.page("plan_detail", "{{ trip }}", '''
<a href="{% url 'plan_list' %}">Back to my plans</a>
<h1 class="h3 mt-2">{{ trip }}</h1>
<p class="text-secondary">
  {{ trip.start_time|time:"h:i A" }} to {{ trip.end_time|time:"h:i A" }}
  | <a href="{% url 'trip_detail' trip.pk %}">Trip details</a>
</p>
{% include "travel/_plan.html" %}
<a class="btn btn-outline-danger btn-sm mt-3" href="{% url 'plan_delete' result.pk %}">Delete plan</a>''')
    o.page("plan_list", "My plans", '''
<h1 class="h3">My plans</h1>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Trip date</th><th>City</th><th>Stops</th><th>Cost</th><th>Distance</th><th></th></tr></thead>
    <tbody>
      {% for plan in plans %}
      <tr>
        <td>{{ plan.trip.date|date:"d M Y" }}</td>
        <td>{{ plan.trip.city }}</td>
        <td>{{ plan.stops|length }}</td>
        <td>Rs {{ plan.total_cost }}</td>
        <td>{{ plan.total_km }} km</td>
        <td><a href="{% url 'plan_detail' plan.pk %}">Open</a></td>
      </tr>
      {% empty %}
      <tr><td colspan="6">No plans yet. <a href="{% url 'trip_create' %}">Plan a trip</a></td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>''')
    o.menu("Plan a trip", "plan_list", "My plans")
    o.replace("travel/admin.py", "import Place, Trip\n", "import Place, Plan, Trip\n")
    o.append("travel/admin.py", '''

@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ["trip", "total_cost", "total_km", "tips_source", "created_at"]
''')

LESSON = k.t(dict(
    title="Save plans and show history",
    goal="Save every plan, so students can open old plans and compare them.",
    outcomes=["Save a full plan with JSONField", "Move shared logic to a service", "Check the owner through a linked table"],
    analogy="A travel agent gives you a printed plan and keeps a copy in your file. Next time you can say: the same as last year, please.",
    concepts=[("JSONField", "Here it keeps the full list of stops, exactly as it was planned."),
              ("Service function", "One function that does the full work, used by pages and later by the API."),
              ("select_related", "Reads linked rows in one database query.")],
    code=[("travel/services/planning.py", "def save_plan", 4, "One function for everything", ["Plan, get tips, save.", "`**result` fills stops, skipped, cost and distance."]),
          ("travel/views.py", "def trip_detail", 7, "A very short view", ["GET shows the trip. POST makes a plan.", "Then we open the saved plan."]),
          ("travel/views.py", "def plan_detail", 5, "Check the owner", ["`trip__owner` means: go to the trip, then to its owner.", "Other users get a 404 page."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/plans/",
    build=["Create the `Plan` model and migrate.", "Write `services/planning.py`.", "Make `trip_detail` save the plan and redirect.", "Add list, detail and delete pages.", "Add My plans to the menu."],
    expected=["After Make my plan you go to a saved plan page", "My plans lists cost, distance and number of stops", "Plans are still there after you log in again"],
    mistakes=[("`no such table: travel_plan`", "Run `makemigrations` and `migrate`."),
              ("Plans of all users are visible", "Filter with `trip__owner=request.user`."),
              ("An old plan does not change when a place changes", "This is correct. The plan keeps a copy of the stops.")],
    task=["Create a Plan model that stores the stops and totals.", "Save every plan automatically.", "Create a list page and a plan page.", "Allow the owner to delete a plan."],
    done=["Two plans appear in My plans", "Another user cannot open your plan"],
    extra="Add a Print button that hides the menu when printing.",
    quiz=[("Why do we save a copy of the stops?", "So an old plan stays the same even if a place changes later."),
          ("What does trip__owner mean?", "Follow the link from the plan to its trip, then to the owner."),
          ("Why use select_related?", "To avoid a separate query for each row.")]))
