from common import RUN
from text import K


def code(o):
    o = K.ops(o)
    M, V = "outfits/models.py", "outfits/views.py"
    o.append(M, '''

class Plan(models.Model):
    """One saved result: the weather of that moment and the best outfits."""
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="plans"
    )
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name="plans")
    occasion = models.CharField(max_length=10, choices=OCCASIONS)
    only_mine = models.BooleanField(default=False)
    weather = models.JSONField(default=dict)
    outfits = models.JSONField(default=list)
    tip = models.TextField(blank=True)
    tip_source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.get_occasion_display()} in {self.city}"
''')
    o.migration("plan")
    o.write("outfits/services/make_plan.py", '''
"""Does the full job: weather, outfits, tip and saving."""
from outfits.models import ClothingItem, Plan

from .ai import get_tip
from .stylist import make_outfits
from .weather import get_weather


def make_plan(user, city, occasion, source="live", only_mine=False):
    items = ClothingItem.objects.visible_to(user)
    if only_mine:
        items = items.filter(owner=user)
    weather = get_weather(city, source)
    outfits = make_outfits(items, weather, occasion)
    tip, tip_source = get_tip(outfits, weather, occasion)
    return Plan.objects.create(
        owner=user, city=city, occasion=occasion, only_mine=only_mine,
        weather=weather, outfits=outfits, tip=tip, tip_source=tip_source,
    )
''')
    o.replace(V, "import ClothingItem\nfrom .services.ai import get_tip\nfrom .services.stylist import make_outfits\n", "import ClothingItem, Plan\nfrom .services.make_plan import make_plan\n")
    f = o.root / V; t = f.read_text(); i = t.index('    context = {"form": form}\n    if request.method')
    o.write(V, t[:i] + '''    if request.method == "POST" and form.is_valid():
        plan = make_plan(request.user, **form.cleaned_data)
        return redirect("plan_detail", pk=plan.pk)
    return render(request, "outfits/wear.html", {"form": form})


@login_required
def plan_list(request):
    plans = request.user.plans.select_related("city")
    return render(request, "outfits/plan_list.html", {"plans": plans})


@login_required
def plan_detail(request, pk):
    plan = get_object_or_404(Plan, pk=pk, owner=request.user)
    context = {"plan": plan, "weather": plan.weather, "outfits": plan.outfits,
               "tip": plan.tip, "tip_source": plan.tip_source}
    return render(request, "outfits/plan_detail.html", context)


@login_required
def plan_delete(request, pk):
    plan = get_object_or_404(Plan, pk=pk, owner=request.user)
    if request.method == "POST":
        plan.delete()
        messages.success(request, "Plan deleted.")
        return redirect("plan_list")
    return render(request, "outfits/confirm_delete.html", {"object": plan})
''')
    o.urls("wear", 'path("history/", views.plan_list, name="plan_list")', 'path("history/<int:pk>/", views.plan_detail, name="plan_detail")', 'path("history/<int:pk>/delete/", views.plan_delete, name="plan_delete")')
    o.write("@T@wear.html", '''
{% extends "outfits/base.html" %}

{% block title %}What to wear | Weather Wardrobe{% endblock %}

{% block content %}
<div class="row justify-content-center">
  <div class="col-lg-6">
    <h1 class="h3">What to wear</h1>
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "outfits/_fields.html" %}
      <button class="btn btn-brand" type="submit">Show outfits</button>
    </form>
  </div>
</div>
{% endblock %}
''')
    o.write("@T@plan_detail.html", '''
{% extends "outfits/base.html" %}

{% block title %}{{ plan }} | Weather Wardrobe{% endblock %}

{% block content %}
<a href="{% url 'plan_list' %}">Back to history</a>
<h1 class="h3 mt-3">{{ plan }}</h1>
<p class="text-secondary">
  {{ plan.created_at|date:"d M Y, h:i A" }}{% if plan.only_mine %} | Only my own clothes{% endif %}
</p>
{% include "outfits/_result.html" %}
<a class="btn btn-brand btn-sm mt-3" href="{% url 'wear' %}">New plan</a>
<a class="btn btn-outline-danger btn-sm mt-3" href="{% url 'plan_delete' plan.pk %}">Delete</a>
{% endblock %}
''')
    o.write("@T@plan_list.html", '''
{% extends "outfits/base.html" %}

{% block title %}History | Weather Wardrobe{% endblock %}

{% block content %}
<h1 class="h3">My plans</h1>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Date</th><th>Plan</th><th>Weather</th><th>Best score</th><th></th></tr></thead>
    <tbody>
      {% for plan in plans %}
      <tr>
        <td>{{ plan.created_at|date:"d M Y" }}</td>
        <td>{{ plan }}</td>
        <td>{{ plan.weather.temperature }}&deg;C, {{ plan.weather.rain }}% rain
          <small class="text-secondary d-block">{{ plan.weather.source|title }}</small></td>
        <td><strong>{{ plan.outfits.0.score|default:0 }}%</strong></td>
        <td><a href="{% url 'plan_detail' plan.pk %}">Open</a></td>
      </tr>
      {% empty %}
      <tr><td colspan="5">No plans yet. <a href="{% url 'wear' %}">Make your first plan</a></td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>
{% endblock %}
''')
    o.nav("Weather", "plan_list", "History", only_users=True)
    o.replace("outfits/admin.py", "import City, ClothingItem\n", "import City, ClothingItem, Plan\n")
    o.append("outfits/admin.py", '''

@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ["owner", "city", "occasion", "tip_source", "created_at"]
''')


LESSON = K.lesson(
    title="Save plans and show history",
    goal="Save every plan with its weather, so users can look at good outfits again.",
    outcomes=["Save lists and dictionaries with JSONField", "Move shared logic to a service", "Build a history page"],
    analogy="People take a photo of an outfit that looked good at a wedding. Next time they do not start from zero. Our history page is that photo album.",
    concepts=[("JSONField", "One column that can keep Python lists and dictionaries, such as the weather."),
              ("Service function", "One function that does the full job, used by pages and later by the API."),
              ("Snapshot", "The plan keeps the weather of that moment. It does not change tomorrow.")],
    code=[("outfits/services/make_plan.py", "def make_plan", 11, "One function for the full job", ["Clothes, weather, outfits, tip, save.", "Only clothes that the user may see are used."]),
          ("outfits/views.py", "def wear", 6, "A very short view", ["All the work is in the service.", "Redirect to the saved plan."]),
          ("outfits/views.py", "def plan_detail", 5, "Open one plan", ["Only the owner can open it.", "Other users get a 404 page."])],
    run=RUN, open="http://127.0.0.1:8000/wear/",
    build=["Create the `Plan` model and migrate.", "Write `services/make_plan.py`.", "Make the `wear` view save and redirect.", "Add list, detail and delete pages.", "Add History to the menu."],
    expected=["After Show outfits you go to a saved plan", "History shows city, weather and best score", "Plans are still there after you log in again"],
    mistakes=[("`no such table: outfits_plan`", "Run `makemigrations` and `migrate`."),
              ("Plans of all users are visible", "Use `request.user.plans`, not `Plan.objects.all()`."),
              ("An old link opens a 404 page", "The item was deleted later. The saved plan keeps its name.")],
    task=["Create a Plan model that stores the weather and the outfits.", "Save every plan automatically.", "Create a history page and a plan page.", "Allow the owner to delete a plan."],
    done=["Two plans appear in the history", "Another user cannot open your plan"],
    extra="Add a I wore this button and count how often each outfit was worn.",
    quiz=[("What can a JSONField store?", "Lists, dictionaries, numbers and text."),
          ("Why do we save the weather too?", "So the user can see why the outfit was chosen that day."),
          ("Why is the logic in a service and not in the view?", "So the API can use the same function.")])
