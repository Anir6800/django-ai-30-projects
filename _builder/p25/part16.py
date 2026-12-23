from common import L16, M16, PAGES_SNIP, pagination
from text import K


def code(o):
    o = K.ops(o)
    V = "notebook/views.py"
    o.replace(V, "from django.shortcuts", "from django.core.paginator import Paginator\nfrom django.db.models import Q\nfrom django.shortcuts")
    o.replace(V, '''    recipes = Recipe.objects.visible_to(request.user)
    return render(request, "notebook/recipe_list.html", {"recipes": recipes})
''', '''    recipes = Recipe.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    meal = request.GET.get("meal", "")
    if query:
        # distinct() is needed, because one recipe can match with several ingredients.
        recipes = recipes.filter(
            Q(title__icontains=query) | Q(ingredients__name__icontains=query)
        ).distinct()
    if meal in dict(MEALS):
        recipes = recipes.filter(meal=meal)
    page = Paginator(recipes, 6).get_page(request.GET.get("page"))
    context = {"page": page, "query": query, "meal": meal, "meals": MEALS}
    return render(request, "notebook/recipe_list.html", context)
''')
    o.replace(V, "import PlannedMeal,", "import MEALS, PlannedMeal,")
    o.replace(V, '''    return render(request, "notebook/shopping_list.html", {"lists": lists})
''', '''    status = request.GET.get("status", "")
    if status in ("open", "finished"):
        lists = lists.filter(finished=status == "finished")
    page = Paginator(lists, 10).get_page(request.GET.get("page"))
    return render(request, "notebook/shopping_list.html", {"page": page, "status": status})
''')
    pagination(o)
    R, H = "@T@recipe_list.html", "@T@shopping_list.html"
    o.replace(R, '''<div class="row g-3">
  {% for recipe in recipes %}''', '''<form class="row g-2 mb-3" method="get">
  <div class="col-md"><input class="form-control" type="search" name="q" value="{{ query }}"
       placeholder="Search by title or ingredient" aria-label="Search recipes"></div>
  <div class="col-md-auto"><select class="form-select" name="meal" aria-label="Meal">
    <option value="">All meals</option>
    {% for value, label in meals %}
    <option value="{{ value }}" {% if value == meal %}selected{% endif %}>{{ label }}</option>
    {% endfor %}
  </select></div>
  <div class="col-md-auto"><button class="btn btn-brand w-100" type="submit">Search</button></div>
</form>

<div class="row g-3">
  {% for recipe in page %}''')
    o.replace(R, '''  {% endfor %}
</div>
{% endblock %}''', '''  {% endfor %}
</div>
{% include "notebook/_pagination.html" %}
{% endblock %}''')
    o.replace(H, '''<div class="table-responsive">''', '''<form class="d-flex gap-2 mb-3" method="get">
  <select class="form-select w-auto" name="status" aria-label="Status">
    <option value="">All lists</option>
    <option value="open" {% if status == "open" %}selected{% endif %}>Open</option>
    <option value="finished" {% if status == "finished" %}selected{% endif %}>Finished</option>
  </select>
  <button class="btn btn-brand" type="submit">Filter</button>
</form>
<div class="table-responsive">''')
    o.replace(H, "in lists %}", "in page %}")
    o.replace(H, "No lists yet.", "No lists found.")
    o.replace(H, '''  </table>
</div>
''', '''  </table>
</div>
{% include "notebook/_pagination.html" %}
''')


LESSON = K.lesson(L16,
    goal="Help users find a recipe by its name, an ingredient or the meal.",
    outcomes=["Search in a linked table", "Filter by meal and status", "Split a long list into pages"],
    analogy="A good recipe notebook has coloured tabs for breakfast and dinner, and an index at the end. Tabs are our filters, the index is our search, and page numbers are the paginator.",
    code=[("notebook/views.py", 'query = request.GET', 10, "Search in two tables", ["`ingredients__name` looks inside the linked ingredient rows.", "`distinct()` stops the same recipe from appearing twice."]),
          ("notebook/views.py", "page = Paginator(recipes", 3, "Cut into pages", ["Each page has 6 recipes.", "`get_page` also handles wrong page numbers safely."]),
          PAGES_SNIP],
    open="http://127.0.0.1:8000/recipes/?q=onion",
    build=["Read `q` and `meal` from `request.GET`.", "Filter with `Q` objects and `distinct()`.", "Use `Paginator` with 6 recipes per page.", "Create `_pagination.html`.", "Add a status filter to the shopping lists."],
    expected=["Searching `onion` shows only recipes with onion", "`/recipes/` shows 6 recipes and page numbers below them", "The search word stays when you change the page"],
    mistakes=[("The same recipe is there twice", "Add `.distinct()` after a search in linked rows.")] + M16[:2],
    task=["Add a search box to the recipes page.", "Search in the title and in the ingredients.", "Show 6 recipes on each page.", "Add a filter for open and finished lists."],
    done=["?q=paneer shows only recipes with paneer", "Search and page number work together"],
    extra="Add a filter for recipes under 20 minutes.")
