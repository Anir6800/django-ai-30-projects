from common import L16, M16, PAGES_SNIP, pagination
from text import K


def code(o):
    o = K.ops(o)
    V = "recipes/views.py"
    o.replace(V, "from django.shortcuts", "from django.core.paginator import Paginator\nfrom django.db.models import Q\nfrom django.shortcuts")
    o.replace(V, '''    recipes = Recipe.objects.visible_to(request.user)
    return render(request, "recipes/recipe_list.html", {"recipes": recipes})
''', '''    recipes = Recipe.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    diet = request.GET.get("diet", "")
    minutes = request.GET.get("minutes", "")
    if query:
        recipes = recipes.filter(Q(title__icontains=query) | Q(ingredients__icontains=query))
    if diet in dict(DIETS):
        recipes = recipes.filter(diet=diet)
    if minutes in ("15", "30"):
        recipes = recipes.filter(minutes__lte=minutes)
    page = Paginator(recipes, 6).get_page(request.GET.get("page"))
    context = {"page": page, "query": query, "diet": diet, "minutes": minutes, "diets": DIETS}
    return render(request, "recipes/recipe_list.html", context)
''')
    o.replace(V, "import FoodProfile, FoodSearch, Recipe\n", "import DIETS, FoodProfile, FoodSearch, Recipe\n")
    o.replace(V, '''    return render(request, "recipes/search_list.html", {"searches": request.user.searches.all()})
''', '''    searches = request.user.searches.all()
    level = request.GET.get("level", "")
    if level == "low":
        searches = searches.filter(best_score__lt=50)
    elif level == "high":
        searches = searches.filter(best_score__gte=50)
    page = Paginator(searches, 10).get_page(request.GET.get("page"))
    return render(request, "recipes/search_list.html", {"page": page, "level": level})
''')
    pagination(o)
    R, H = "@T@recipe_list.html", "@T@search_list.html"
    o.replace(R, '''<div class="row g-3">
  {% for recipe in recipes %}''', '''<form class="row g-2 mb-3" method="get">
  <div class="col-md"><input class="form-control" type="search" name="q" value="{{ query }}"
       placeholder="Search by title or ingredient" aria-label="Search recipes"></div>
  <div class="col-6 col-md-auto"><select class="form-select" name="diet" aria-label="Diet">
    <option value="">All diets</option>
    {% for value, label in diets %}
    <option value="{{ value }}" {% if value == diet %}selected{% endif %}>{{ label }}</option>
    {% endfor %}
  </select></div>
  <div class="col-6 col-md-auto"><select class="form-select" name="minutes" aria-label="Cooking time">
    <option value="">Any time</option>
    <option value="15" {% if minutes == "15" %}selected{% endif %}>Up to 15 minutes</option>
    <option value="30" {% if minutes == "30" %}selected{% endif %}>Up to 30 minutes</option>
  </select></div>
  <div class="col-md-auto"><button class="btn btn-brand w-100" type="submit">Search</button></div>
</form>

<div class="row g-3">
  {% for recipe in page %}''')
    o.replace(R, '''  {% endfor %}
</div>
{% endblock %}''', '''  {% endfor %}
</div>
{% include "recipes/_pagination.html" %}
{% endblock %}''')
    o.replace(H, '''<div class="table-responsive">''', '''<form class="d-flex gap-2 mb-3" method="get">
  <select class="form-select w-auto" name="level" aria-label="Match filter">
    <option value="">All matches</option>
    <option value="high" {% if level == "high" %}selected{% endif %}>50% and above</option>
    <option value="low" {% if level == "low" %}selected{% endif %}>Below 50%</option>
  </select>
  <button class="btn btn-brand" type="submit">Filter</button>
</form>
<div class="table-responsive">''')
    o.replace(H, "in searches %}", "in page %}")
    o.replace(H, "No searches yet.", "No searches found.")
    o.replace(H, '''  </table>
</div>
''', '''  </table>
</div>
{% include "recipes/_pagination.html" %}
''')


LESSON = K.lesson(L16,
    goal="Help users find a recipe quickly by word, diet and cooking time.",
    outcomes=["Search in several fields", "Combine filters", "Split a long list into pages"],
    analogy="A thick cookbook has an index at the back, chapters and page numbers. Search is the index, filters are the chapters, and the paginator gives the page numbers.",
    code=[("recipes/views.py", 'query = request.GET', 11, "Search and filter together", ["`|` between `Q` objects means OR.", "Each filter makes the list smaller.", "Only known diet values are used."]),
          ("recipes/views.py", "page = Paginator(recipes", 3, "Cut into pages", ["Each page has 6 recipes.", "`get_page` also handles wrong page numbers safely."]),
          PAGES_SNIP],
    open="http://127.0.0.1:8000/recipes/?q=onion",
    build=["Read `q`, `diet` and `minutes` from `request.GET`.", "Filter with `Q` objects and `minutes__lte`.", "Use `Paginator` with 6 recipes per page.", "Create `_pagination.html`.", "Add a match filter to the history page."],
    expected=["Searching `onion` shows only recipes with onion", "`/recipes/` shows 6 recipes and page numbers below them", "The filters stay when you change the page"],
    mistakes=M16,
    task=["Add a search box to the recipes page.", "Add filters for diet and cooking time.", "Show 6 recipes on each page.", "Add a match filter to the history page."],
    done=["?q=paneer shows only recipes with paneer", "Search, filters and page number work together"],
    extra="Add a dropdown to sort recipes by title or by cooking time.")
