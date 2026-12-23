from common import RUN
from text import K


def code(o):
    o = K.ops(o)
    M, V, F = "notebook/models.py", "notebook/views.py", "notebook/forms.py"
    o.replace(M, "import MinValueValidator\n", "import MaxValueValidator, MinValueValidator\n")
    o.append(M, '''

class PlannedMeal(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="planned_meals"
    )
    date = models.DateField()
    meal = models.CharField(max_length=10, choices=MEALS, default="dinner")
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE)
    servings = models.PositiveSmallIntegerField(
        default=4, help_text="How many people will eat?",
        validators=[MinValueValidator(1), MaxValueValidator(50)],
    )

    class Meta:
        ordering = ["date", "id"]

    def __str__(self):
        return f"{self.recipe} on {self.date:%d %b}"
''')
    o.migration("planned_meal")
    o.write("notebook/services/__init__.py", "")
    o.write("notebook/services/shopping.py", '''
"""Adds the ingredients of all planned meals into one shopping list."""
from math import ceil

# Every unit has a kind and a size. We count weight in g and volume in ml.
UNITS = {
    "g": ("weight", 1), "kg": ("weight", 1000),
    "ml": ("volume", 1), "tsp": ("volume", 5), "tbsp": ("volume", 15),
    "cup": ("volume", 240), "l": ("volume", 1000),
    "piece": ("count", 1),
}


def word_key(name):
    """Onion and onions, tomato and tomatoes get the same key."""
    return name.strip().lower().removesuffix("s").removesuffix("e")


def combine(meals):
    totals = {}
    for meal in meals:
        for item in meal.recipe.ingredients.all():
            kind, size = UNITS[item.unit]
            amount = item.amount * size * meal.servings / meal.recipe.servings
            key = (word_key(item.name), kind)
            row = totals.setdefault(key, {"name": item.name, "total": 0, "recipes": []})
            row["total"] += amount
            if meal.recipe.title not in row["recipes"]:
                row["recipes"].append(meal.recipe.title)
    rows = [
        {"name": row["name"], "amount": show_amount(row["total"], kind), "recipes": row["recipes"]}
        for (_, kind), row in totals.items()
    ]
    return sorted(rows, key=lambda row: row["name"].lower())


def show_amount(total, kind):
    """Changes g, ml or pieces into an amount that is easy to buy or measure."""
    if kind == "count":
        return str(ceil(total))  # nobody can buy half an onion
    if kind == "weight":
        return f"{nice(total / 1000)} kg" if total >= 1000 else f"{ceil(total)} g"
    if total >= 60:
        return f"{nice(total / 240)} cup ({ceil(total)} ml)"
    if total >= 15:
        return f"{nice(total / 15)} tbsp"
    return f"{nice(total / 5)} tsp"


def nice(number):
    """Rounds up to the next quarter: 0.44 becomes 0.5."""
    return f"{ceil(round(float(number) * 4, 4)) / 4:g}"
''')
    o.write("notebook/services/plan.py", '''
"""Finds the planned meals of one week."""
from datetime import date, timedelta

from django.utils import timezone

from .shopping import combine


def week_start(text):
    """Monday of the given week. Wrong or missing text means this week."""
    try:
        day = date.fromisoformat(text)
        if not 2000 <= day.year <= 2100:
            raise ValueError
    except ValueError:
        day = timezone.localdate()
    return day - timedelta(days=day.weekday())


def week_meals(user, start):
    meals = user.planned_meals.filter(date__range=[start, start + timedelta(days=6)])
    return meals.select_related("recipe").prefetch_related("recipe__ingredients")


def week_plan(user, start):
    meals = list(week_meals(user, start))
    days = [start + timedelta(days=n) for n in range(7)]
    return {
        "start": start,
        "previous": start - timedelta(days=7),
        "next": start + timedelta(days=7),
        "days": [(day, [meal for meal in meals if meal.date == day]) for day in days],
        "items": combine(meals),
    }
''')
    o.replace(F, "import Ingredient, Recipe\n", "import Ingredient, PlannedMeal, Recipe\n")
    o.append(F, '''

class PlanForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = PlannedMeal
        fields = ["date", "meal", "recipe", "servings"]
        widgets = {"date": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"})}

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["recipe"].queryset = Recipe.objects.visible_to(user)
''')
    o.replace(V, "import IngredientFormSet, RecipeForm, SignUpForm\nfrom .models import Recipe\n", "import IngredientFormSet, PlanForm, RecipeForm, SignUpForm\nfrom .models import PlannedMeal, Recipe\nfrom .services.plan import week_plan, week_start\n")
    o.replace(V, "from django.shortcuts import get_object_or_404, redirect, render\n", "from django.shortcuts import get_object_or_404, redirect, render\nfrom django.utils import timezone\n")
    o.append(V, '''

@login_required
def plan(request):
    start = week_start(request.GET.get("week", ""))
    form = PlanForm(request.POST or None, user=request.user, initial={"date": first_day(start)})
    if request.method == "POST" and form.is_valid():
        meal = form.save(commit=False)
        meal.owner = request.user
        meal.save()
        messages.success(request, f"Added {meal}.")
        return redirect_to_week(meal.date)
    return render(request, "notebook/plan.html", {"form": form, "plan": week_plan(request.user, start)})


def first_day(start):
    """Today if it is in this week, otherwise Monday."""
    today = timezone.localdate()
    return today if week_start(today.isoformat()) == start else start


def redirect_to_week(day):
    return redirect(f"{reverse('plan')}?week={day.isoformat()}")


@login_required
@require_POST
def plan_delete(request, pk):
    meal = get_object_or_404(PlannedMeal, pk=pk, owner=request.user)
    day = meal.date
    meal.delete()
    return redirect_to_week(day)
''')
    o.replace(V, "from django.utils import timezone\n", "from django.urls import reverse\nfrom django.utils import timezone\nfrom django.views.decorators.http import require_POST\n")
    o.urls("recipe_ingredients", 'path("plan/", views.plan, name="plan")', 'path("plan/<int:pk>/delete/", views.plan_delete, name="plan_delete")')
    o.write("@T@plan.html", '''
{% extends "notebook/base.html" %}

{% block title %}Week plan | Recipe Notebook{% endblock %}

{% block content %}
<div class="d-flex flex-wrap gap-2 align-items-center mb-3">
  <h1 class="h3 mb-0 me-auto">Week of {{ plan.start|date:"d M Y" }}</h1>
  <a class="btn btn-outline-secondary btn-sm" href="?week={{ plan.previous|date:'Y-m-d' }}">Previous week</a>
  <a class="btn btn-outline-secondary btn-sm" href="?week={{ plan.next|date:'Y-m-d' }}">Next week</a>
</div>
<div class="row g-3">
  <div class="col-lg-3">
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "notebook/_fields.html" %}
      <button class="btn btn-brand" type="submit">Add meal</button>
    </form>
  </div>
  <div class="col-lg-4">
    <div class="card card-body">
      <h2 class="h5">Meals</h2>
      {% for day, meals in plan.days %}
      <div class="border-top py-2" data-date="{{ day|date:'Y-m-d' }}">
        <strong>{{ day|date:"D d M" }}</strong>
        {% for meal in meals %}
        <form method="post" action="{% url 'plan_delete' meal.pk %}" class="d-flex justify-content-between">
          {% csrf_token %}
          <span>{{ meal.get_meal_display }}: {{ meal.recipe.title }} for {{ meal.servings }}</span>
          <button class="btn btn-link btn-sm text-danger p-0" aria-label="Remove {{ meal.recipe.title }}">Remove</button>
        </form>
        {% endfor %}
      </div>
      {% endfor %}
    </div>
  </div>
  <div class="col-lg-5">
    <div class="card card-body">
      <h2 class="h5">Shopping list</h2>
      {% if plan.items %}
      <table class="table table-sm mb-0">
        {% for item in plan.items %}
        <tr><td>{{ item.name }}</td><td class="fw-semibold text-nowrap">{{ item.amount }}</td>
          <td class="small text-secondary">{{ item.recipes|join:", " }}</td></tr>
        {% endfor %}
      </table>
      {% else %}
      <p class="mb-0">Add a meal. Its ingredients will appear here.</p>
      {% endif %}
    </div>
  </div>
</div>
{% endblock %}
''')
    # This line would be too long for one row on a slide.
    o.replace(V, '''    return render(request, "notebook/plan.html", {"form": form, "plan": week_plan(request.user, start)})
''', '''    context = {"form": form, "plan": week_plan(request.user, start)}
    return render(request, "notebook/plan.html", context)
''')
    o.nav("About", "plan", "Week plan", only_users=True)
    o.replace("@T@home.html", '''href="{% url 'recipe_list' %}">Browse recipes''', '''href="{% url 'plan' %}">Plan my week''')
    o.replace("notebook/admin.py", "import Ingredient, Recipe", "import Ingredient, PlannedMeal, Recipe")
    o.append("notebook/admin.py", '''

@admin.register(PlannedMeal)
class PlannedMealAdmin(admin.ModelAdmin):
    list_display = ["date", "meal", "recipe", "servings", "owner"]
''')


LESSON = K.lesson(
    title="Main logic: week plan and shopping list",
    goal="Plan meals for a week and add all ingredients into one shopping list with the right amounts.",
    outcomes=["Change amounts for more or fewer people", "Convert units before adding", "Group equal items in a dictionary"],
    analogy="Three cooks give you three slips: 2 spoons, half a cup and 100 ml of oil. You cannot add spoons to cups. First change everything to ml, then add. Our code does the same.",
    concepts=[("Scaling", "Amount x people you cook for / people in the recipe."),
              ("Base unit", "One common unit for adding: g for weight, ml for volume."),
              ("Grouping", "A dictionary keeps one total for each food.")],
    code=[("notebook/services/shopping.py", "def combine", 9, "Scale, convert, add", ["1 cup for 2 people becomes 2 cups for 4 people.", "The key is the food and its kind, so onion and onions are added together."]),
          ("notebook/services/shopping.py", "def show_amount", 11, "Show a useful amount", ["Pieces are rounded up. Nobody can buy half an onion.", "`nice` rounds up to the next quarter, so 0.44 cup becomes 0.5 cup."]),
          ("notebook/services/plan.py", "def week_start", 9, "Find Monday", ["`weekday()` is 0 for Monday and 6 for Sunday.", "Wrong text in the address does not crash the page."])],
    run=RUN, open="http://127.0.0.1:8000/plan/",
    build=["Create the `PlannedMeal` model and migrate.", "Write `services/shopping.py`.", "Write `services/plan.py` for the seven days.", "Create `PlanForm`, the views and URLs.", "Create `plan.html` with form, week and list.", "Plan Vegetable Pulao for 6 and Lemon Rice for 4."],
    expected=["Pulao for 6 and Lemon Rice for 4 need 5 cups of rice", "Next to each food you see which dishes need it", "Previous week and Next week change the plan"],
    mistakes=[("The amount does not change with servings", "Multiply by `meal.servings` and divide by `recipe.servings`."),
              ("Onion is on the list twice", "Compare the `word_key`, not the full name. Check the unit too."),
              ("Rice is there in g and in cups", "This is expected. A cup of rice and a cup of flour have different weights, so we do not guess.")],
    task=["Let the user plan a dish for a day and a number of people.", "Scale every ingredient to that number.", "Convert units and add equal foods together.", "Show one shopping list for the week."],
    done=["Two dishes with onion give one onion line", "Changing the week changes the list"],
    extra="Add a Copy last week button.",
    quiz=[("A recipe for 2 needs 200 g paneer. How much for 6?", "600 g"),
          ("Why do we convert before adding?", "Because 1 cup + 1 tbsp is not 2 of anything."),
          ("How many ml are 2 cups in our app?", "480 ml")])
