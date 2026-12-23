from common import RUN
from text import K


def code(o):
    o = K.ops(o)
    M, V = "recipes/models.py", "recipes/views.py"
    o.append(M, '''

class FoodSearch(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="searches"
    )
    ingredients = models.TextField(max_length=1000)
    max_minutes = models.PositiveSmallIntegerField(null=True, blank=True)
    diet = models.CharField(max_length=10, choices=DIETS)
    allergies = models.JSONField(default=list)
    best_score = models.PositiveSmallIntegerField(default=0)
    results = models.JSONField(default=list)
    hidden = models.JSONField(default=dict)
    not_known = models.JSONField(default=list)
    idea = models.JSONField(default=dict)
    idea_source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name_plural = "food searches"

    def __str__(self):
        return self.ingredients[:60]
''')
    o.migration("food_search")
    o.write("recipes/services/search.py", '''
"""Runs one full search and saves it."""
from recipes.models import FoodProfile, FoodSearch, Ingredient, Recipe

from .finder import build_index, find_recipes, split_names
from .ideas import get_idea


def run_search(user, ingredients, max_minutes=None):
    profile, created = FoodProfile.objects.get_or_create(owner=user)
    foods = list(Ingredient.objects.all())
    recipes = Recipe.objects.visible_to(user)
    result = find_recipes(ingredients, profile, recipes, foods, max_minutes)
    idea, source = get_idea(split_names(ingredients), profile, build_index(foods))
    best = result["results"][0]["score"] if result["results"] else 0
    return FoodSearch.objects.create(
        owner=user, ingredients=ingredients, max_minutes=max_minutes,
        diet=profile.diet, allergies=profile.allergies, best_score=best,
        idea=idea, idea_source=source, **result,
    )
''')
    o.replace(V, "import FoodProfile, Ingredient, Recipe\nfrom .services.finder import build_index, find_recipes, split_names\nfrom .services.ideas import get_idea\n", "import FoodProfile, FoodSearch, Recipe\nfrom .services.search import run_search\n")
    f = o.root / V; t = f.read_text(); i = t.index("    context = {\"form\": form, \"profile\": profile}\n")
    o.write(V, t[:i] + '''    if request.method == "POST" and form.is_valid():
        search = run_search(request.user, **form.cleaned_data)
        return redirect("search_detail", pk=search.pk)
    return render(request, "recipes/find.html", {"form": form, "profile": profile})


@login_required
def search_list(request):
    return render(request, "recipes/search_list.html", {"searches": request.user.searches.all()})


@login_required
def search_detail(request, pk):
    search = get_object_or_404(FoodSearch, pk=pk, owner=request.user)
    return render(request, "recipes/search_detail.html", {"result": search})


@login_required
def search_delete(request, pk):
    search = get_object_or_404(FoodSearch, pk=pk, owner=request.user)
    if request.method == "POST":
        search.delete()
        messages.success(request, "Search deleted.")
        return redirect("search_list")
    return render(request, "recipes/confirm_delete.html", {"object": search})
''')
    o.urls("find", 'path("history/", views.search_list, name="search_list")', 'path("history/<int:pk>/", views.search_detail, name="search_detail")', 'path("history/<int:pk>/delete/", views.search_delete, name="search_delete")')
    o.write("@T@find.html", '''
{% extends "recipes/base.html" %}

{% block title %}Find recipes | Recipe Finder{% endblock %}

{% block content %}
<div class="row justify-content-center">
  <div class="col-lg-6">
    <h1 class="h3">Find recipes</h1>
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "recipes/_fields.html" %}
      <button class="btn btn-brand" type="submit">Find recipes</button>
    </form>
    <p class="mt-3">Diet: {{ profile.get_diet_display }}. Allergies: {{ profile.allergies|join:", "|default:"none" }}.
      <a href="{% url 'kitchen' %}">Change</a></p>
  </div>
</div>
{% endblock %}
''')
    o.write("@T@search_detail.html", '''
{% extends "recipes/base.html" %}

{% block title %}Result | Recipe Finder{% endblock %}

{% block content %}
<a href="{% url 'search_list' %}">Back to history</a>
<h1 class="h3 mt-3">Recipes for: {{ result.ingredients }}</h1>
<p class="text-secondary">
  {{ result.created_at|date:"d M Y, h:i A" }} | Diet: {{ result.get_diet_display }} |
  Allergies: {{ result.allergies|join:", "|default:"none" }}
</p>
{% include "recipes/_result.html" %}
<a class="btn btn-brand btn-sm mt-3" href="{% url 'find' %}">New search</a>
<a class="btn btn-outline-danger btn-sm mt-3" href="{% url 'search_delete' result.pk %}">Delete</a>
{% endblock %}
''')
    o.write("@T@search_list.html", '''
{% extends "recipes/base.html" %}

{% block title %}History | Recipe Finder{% endblock %}

{% block content %}
<h1 class="h3">My history</h1>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Date</th><th>Ingredients</th><th>Best recipe</th><th>Match</th><th></th></tr></thead>
    <tbody>
      {% for search in searches %}
      <tr>
        <td>{{ search.created_at|date:"d M Y" }}</td>
        <td>{{ search.ingredients|truncatechars:60 }}</td>
        <td>{{ search.results.0.title|default:"No match" }}</td>
        <td><strong>{{ search.best_score }}%</strong></td>
        <td><a href="{% url 'search_detail' search.pk %}">Open</a></td>
      </tr>
      {% empty %}
      <tr><td colspan="5">No searches yet. <a href="{% url 'find' %}">Find a recipe</a></td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>
{% endblock %}
''')
    o.nav("My kitchen", "search_list", "History")
    o.replace("recipes/admin.py", "import FoodProfile, Ingredient, Recipe", "import FoodProfile, FoodSearch, Ingredient, Recipe")
    o.append("recipes/admin.py", '''

@admin.register(FoodSearch)
class FoodSearchAdmin(admin.ModelAdmin):
    list_display = ["ingredients", "owner", "best_score", "idea_source", "created_at"]
''')


LESSON = K.lesson(
    title="Save results and show history",
    goal="Save every search, so users can open old results and ideas again.",
    outcomes=["Save lists with JSONField", "Move shared logic to a service", "Build a history page"],
    analogy="Mother writes the week's menu on a calendar. Next month she can look back and say: that dish was good, let us make it again.",
    concepts=[("Snapshot", "We save the result as it was that day, even if a recipe changes later."),
              ("Service function", "One function that does the full job, used by pages and later by the API."),
              ("Redirect after POST", "The result has its own address, so a refresh does not search again.")],
    code=[("recipes/services/search.py", "def run_search", 12, "One function for the full job", ["Read the profile, find recipes, get an idea, save.", "`**result` fills results, hidden and not_known."]),
          ("recipes/views.py", "def find", 7, "A very short view", ["All the work is in the service.", "Redirect to the saved result."]),
          ("recipes/views.py", "def search_detail", 3, "Open one result", ["Only the owner can open it.", "Other users get a 404 page."])],
    run=RUN, open="http://127.0.0.1:8000/find/",
    build=["Create the `FoodSearch` model and migrate.", "Write `services/search.py`.", "Make the `find` view save and redirect.", "Add list, detail and delete pages.", "Add Find and History to the menu for logged-in users."],
    expected=["After Find recipes you go to a saved result page", "History lists every search with its best recipe", "Results are still there after you log in again"],
    mistakes=[("`no such table: recipes_foodsearch`", "Run `makemigrations` and `migrate`."),
              ("Results of all users are visible", "Use `request.user.searches`, not `FoodSearch.objects.all()`."),
              ("An old result links to a deleted recipe", "This can happen, because the result is a snapshot. The link shows a 404 page.")],
    task=["Create a FoodSearch model that stores the results.", "Save every search automatically.", "Create a history page and a result page.", "Allow the owner to delete a result."],
    done=["Two searches appear in the history", "Another user cannot open your result"],
    extra="Add a Search again button that fills the form with the old ingredients.",
    quiz=[("What can a JSONField store?", "Lists, dictionaries, numbers and text."),
          ("Why do we save the diet with each search?", "The user may change the profile later, but the old result must stay clear."),
          ("Why is the logic in a service and not in the view?", "So the API can use the same function.")])
