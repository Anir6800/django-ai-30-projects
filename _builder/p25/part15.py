from common import RUN
from text import K


def code(o):
    o = K.ops(o)
    M, V = "notebook/models.py", "notebook/views.py"
    o.append(M, '''

class ShoppingList(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="shopping_lists"
    )
    week = models.DateField()
    finished = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Shopping for the week of {self.week:%d %b %Y}"


class ShoppingItem(models.Model):
    shopping_list = models.ForeignKey(
        ShoppingList, on_delete=models.CASCADE, related_name="items"
    )
    name = models.CharField(max_length=60)
    amount = models.CharField(max_length=40)
    done = models.BooleanField(default=False)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.name}: {self.amount}"
''')
    o.migration("shopping_list")
    o.append("notebook/services/shopping.py", '''

def save_list(user, plan):
    """Saves the list of one week, so it does not change while you are in the shop."""
    with transaction.atomic():
        saved = ShoppingList.objects.create(owner=user, week=plan["start"])
        ShoppingItem.objects.bulk_create(
            ShoppingItem(shopping_list=saved, name=row["name"], amount=row["amount"])
            for row in plan["items"]
        )
    return saved


def save_ticks(shopping_list, item_ids):
    ids = {int(value) for value in item_ids if value.isdecimal()}
    shopping_list.items.exclude(pk__in=ids).update(done=False)
    shopping_list.items.filter(pk__in=ids).update(done=True)
    shopping_list.finished = not shopping_list.items.filter(done=False).exists()
    shopping_list.save()
''')
    o.replace("notebook/services/shopping.py", "from math import ceil\n", "from math import ceil\n\nfrom django.db import transaction\n\nfrom notebook.models import ShoppingItem, ShoppingList\n")
    o.replace(V, "import PlannedMeal, Recipe\n", "import PlannedMeal, Recipe, ShoppingList\n")
    o.replace(V, "from .services.plan import week_plan, week_start\n", "from .services.plan import week_plan, week_start\nfrom .services.shopping import save_list, save_ticks\n")
    o.append(V, '''

@login_required
@require_POST
def shopping_save(request):
    start = week_start(request.POST.get("week", ""))
    plan = week_plan(request.user, start)
    if not plan["items"]:
        messages.warning(request, "Plan a meal with ingredients first.")
        return redirect_to_week(start)
    shopping_list = save_list(request.user, plan)
    return redirect("shopping_detail", pk=shopping_list.pk)


@login_required
def shopping_list(request):
    lists = request.user.shopping_lists.prefetch_related("items")
    return render(request, "notebook/shopping_list.html", {"lists": lists})


@login_required
def shopping_detail(request, pk):
    shopping = get_object_or_404(ShoppingList, pk=pk, owner=request.user)
    if request.method == "POST":
        save_ticks(shopping, request.POST.getlist("done"))
        messages.success(request, "Ticks saved.")
        return redirect("shopping_detail", pk=pk)
    return render(request, "notebook/shopping_detail.html", {"shopping": shopping})


@login_required
def shopping_delete(request, pk):
    shopping = get_object_or_404(ShoppingList, pk=pk, owner=request.user)
    if request.method == "POST":
        shopping.delete()
        messages.success(request, "Shopping list deleted.")
        return redirect("shopping_list")
    return render(request, "notebook/confirm_delete.html", {"object": shopping})
''')
    o.urls("plan_delete", 'path("shopping/", views.shopping_list, name="shopping_list")', 'path("shopping/save/", views.shopping_save, name="shopping_save")', 'path("shopping/<int:pk>/", views.shopping_detail, name="shopping_detail")', 'path("shopping/<int:pk>/delete/", views.shopping_delete, name="shopping_delete")')
    o.replace("@T@plan.html", '''      </table>
''', '''      </table>
      <form method="post" action="{% url 'shopping_save' %}" class="mt-3">
        {% csrf_token %}
        <input type="hidden" name="week" value="{{ plan.start|date:'Y-m-d' }}">
        <button class="btn btn-brand w-100" type="submit">Save this list</button>
      </form>
''')
    o.write("@T@shopping_list.html", '''
{% extends "notebook/base.html" %}

{% block title %}Shopping lists | Recipe Notebook{% endblock %}

{% block content %}
<h1 class="h3">My shopping lists</h1>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Week of</th><th>Items</th><th>Status</th><th></th></tr></thead>
    <tbody>
      {% for shopping in lists %}
      <tr>
        <td>{{ shopping.week|date:"d M Y" }}</td>
        <td>{{ shopping.items.all|length }}</td>
        <td><span class="badge {% if shopping.finished %}text-bg-success{% else %}text-bg-warning{% endif %}">
          {% if shopping.finished %}Finished{% else %}Open{% endif %}</span></td>
        <td><a href="{% url 'shopping_detail' shopping.pk %}">Open list</a></td>
      </tr>
      {% empty %}
      <tr><td colspan="4">No lists yet. <a href="{% url 'plan' %}">Plan your week</a></td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>
{% endblock %}
''')
    o.write("@T@shopping_detail.html", '''
{% extends "notebook/base.html" %}

{% block title %}Shopping list | Recipe Notebook{% endblock %}

{% block content %}
<a href="{% url 'shopping_list' %}">Back to my lists</a>
<h1 class="h3 mt-3">{{ shopping }}</h1>
<div class="row"><div class="col-lg-7">
  <form method="post" class="card card-body">
    {% csrf_token %}
    {% for item in shopping.items.all %}
    <label class="d-flex gap-2 border-bottom py-1">
      <input class="form-check-input" type="checkbox" name="done" value="{{ item.pk }}" {% if item.done %}checked{% endif %}>
      <span class="{% if item.done %}text-decoration-line-through text-secondary{% endif %}">{{ item.name }}</span>
      <strong class="ms-auto">{{ item.amount }}</strong>
    </label>
    {% endfor %}
    <button class="btn btn-brand mt-3" type="submit">Save ticks</button>
  </form>
  <a class="btn btn-outline-danger btn-sm mt-3" href="{% url 'shopping_delete' shopping.pk %}">Delete</a>
</div></div>
{% endblock %}
''')
    o.nav("Week plan", "shopping_list", "Shopping")
    o.replace("notebook/admin.py", "import Ingredient, PlannedMeal, Recipe", "import Ingredient, PlannedMeal, Recipe, ShoppingItem, ShoppingList")
    o.append("notebook/admin.py", '''

class ShoppingItemInline(admin.TabularInline):
    model = ShoppingItem
    extra = 0


@admin.register(ShoppingList)
class ShoppingListAdmin(admin.ModelAdmin):
    list_display = ["week", "owner", "finished"]
    inlines = [ShoppingItemInline]
''')


LESSON = K.lesson(
    title="Save the shopping list and tick items",
    goal="Save the week's list, tick what you bought and keep old lists.",
    outcomes=["Save a list with many items", "Read many checkboxes from one form", "Use a database transaction"],
    analogy="At home the plan on the fridge can change. But when you go to the shop, you take a written slip in your hand. The slip stays the same and you tick each line.",
    concepts=[("Snapshot", "A saved copy that does not change when the plan changes."),
              ("getlist", "Reads all ticked boxes that have the same name."),
              ("Transaction", "All rows are saved, or none of them. No half lists.")],
    code=[("notebook/services/shopping.py", "def save_list", 9, "Save list and items together", ["`atomic()` cancels everything if one step fails.", "`bulk_create` saves all items with one query."]),
          ("notebook/services/shopping.py", "def save_ticks", 6, "Save the ticks", ["Browsers send only the ticked boxes.", "We search only inside this list, so nobody can tick another user's item."]),
          ("notebook/views.py", "def shopping_detail", 7, "One page for show and save", ["Only the owner can open the list.", "`getlist` returns every ticked number."])],
    run=RUN, open="http://127.0.0.1:8000/plan/",
    build=["Create the `ShoppingList` and `ShoppingItem` models and migrate.", "Write `save_list` and `save_ticks`.", "Add the four views and URLs.", "Add a Save this list button to the plan page.", "Create the list and detail pages.", "Add Shopping to the menu."],
    expected=["Save this list opens a page with checkboxes", "Ticked items get a line through them", "When all items are ticked, the list is Finished"],
    mistakes=[("`no such table: notebook_shoppinglist`", "Run `makemigrations` and `migrate`."),
              ("Only one tick is saved", "Use `request.POST.getlist(\"done\")`, not `get`."),
              ("The saved list does not change after a new meal", "This is expected. It is a snapshot. Save a new list.")],
    task=["Create models for a shopping list and its items.", "Save the list of the week with one button.", "Let the user tick and untick items.", "Show all old lists with their status."],
    done=["Ticks are still there after a refresh", "Another user cannot open your list"],
    extra="Let the user add an extra item, such as soap, to a saved list.",
    quiz=[("Which boxes does a browser send?", "Only the ticked ones."),
          ("What does transaction.atomic do?", "It saves everything or nothing."),
          ("Why do we save a copy of the list?", "So it does not change while the user is shopping.")])
