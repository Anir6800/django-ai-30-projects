from common import PAGINATION_HTML, lesson

T = "plantid/templates/plantid/"

def code(o):
    V = "plantid/views.py"
    o.replace(V, "from django.http import", "from django.core.paginator import Paginator\nfrom django.db.models import Q\nfrom django.http import")
    o.replace(V, "import Identification, LeafPhoto, Plant\n", "import SHAPES, Identification, LeafPhoto, Plant\n")
    o.replace(V, '''.select_related("plant_type")
    return render(request, "plantid/plant_list.html", {"plants": plants})
''', '''.select_related("plant_type")
    query = request.GET.get("q", "").strip()
    shape = request.GET.get("shape", "")
    if query:
        plants = plants.filter(
            Q(name__icontains=query)
            | Q(local_name__icontains=query)
            | Q(plant_type__name__icontains=query)
        )
    if shape:
        plants = plants.filter(leaf_shape=shape)
    page = Paginator(plants, 6).get_page(request.GET.get("page"))
    context = {"page": page, "query": query, "shape": shape, "shapes": SHAPES}
    return render(request, "plantid/plant_list.html", context)
''')
    o.replace(V, '''.prefetch_related("matches__plant")
    return render(request, "plantid/result_list.html", {"results": results})
''', '''.prefetch_related("matches__plant")
    confidence = request.GET.get("confidence", "")
    if confidence:
        results = results.filter(confidence=confidence)
    page = Paginator(results, 10).get_page(request.GET.get("page"))
    context = {"page": page, "confidence": confidence, "levels": Identification.CONFIDENCE}
    return render(request, "plantid/result_list.html", context)
''')
    o.write(T + "_pagination.html", PAGINATION_HTML)
    L, C = T + "plant_list.html", T + "result_list.html"
    options = lambda values, name: "{% for key, label in " + values + " %}<option value=\"{{ key }}\" {% if key == " + name + " %}selected{% endif %}>{{ label }}</option>{% endfor %}"
    o.replace(L, '''<div class="row g-3">
  {% for plant in plants %}''', f'''<form class="row g-2 mb-3" method="get">
  <div class="col-md-6"><input class="form-control" type="search" name="q" value="{{{{ query }}}}"
       placeholder="Search by name or plant type" aria-label="Search plants"></div>
  <div class="col-md-4">
    <select class="form-select" name="shape" aria-label="Leaf shape">
      <option value="">All leaf shapes</option>
      {options("shapes", "shape")}
    </select>
  </div>
  <div class="col-md-2 d-grid"><button class="btn btn-brand" type="submit">Search</button></div>
</form>

<div class="row g-3">
  {{% for plant in page %}}''')
    o.replace(L, '''  {% endfor %}
</div>
{% endblock %}''', '''  {% endfor %}
</div>
{% include "plantid/_pagination.html" %}
{% endblock %}''')
    o.replace(C, '''<div class="table-responsive">''', f'''<form class="d-flex gap-2 mb-3" method="get">
  <select class="form-select w-auto" name="confidence" aria-label="Confidence filter">
    <option value="">All confidence levels</option>
    {options("levels", "confidence")}
  </select>
  <button class="btn btn-brand" type="submit">Filter</button>
</form>
<div class="table-responsive">''')
    o.replace(C, "in results %}", "in page %}")
    o.replace(C, "No results yet.", "No results found.")
    o.replace(C, '''  </table>
</div>
''', '''  </table>
</div>
{% include "plantid/_pagination.html" %}
''')

LESSON = lesson(
    title="Search, filters and pagination",
    goal="Help users find a plant or an old result quickly, even when there are hundreds.",
    outcomes=["Search in several fields", "Filter by the leaf shape", "Split a long list into pages"],
    analogy="A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.",
    concepts=[("Query string", "The part of an address after `?`, such as `?q=tulsi&shape=oval`."),
              ("icontains", "Finds text anywhere and ignores capital letters."),
              ("Paginator", "Django's tool that cuts a long list into pages.")],
    code=[("plantid/views.py", "    if query:", 8, "Search and filter", ["`|` between `Q` objects means OR.", "`local_name` finds Hibiscus with the word gudhal.", "Both filters work together."]),
          ("plantid/views.py", "page = Paginator(plants", 3, "Six plants on each page", ["`get_page` also handles wrong page numbers safely.", "The chosen values go back to the page, so the form remembers them."]),
          ("plantid/templates/plantid/_pagination.html", "{% for number", 5, "Page links", ["`{% querystring %}` changes only the page number.", "The search word stays in the address."])],
    open="http://127.0.0.1:8000/plants/?q=tree",
    build=["Read `q` and `shape` from `request.GET` in `plant_list`.", "Filter with `Q` objects.", "Use `Paginator` with 6 plants per page.", "Create `_pagination.html`.", "Add a confidence filter to the history page."],
    expected=["Searching `gudhal` shows Hibiscus", "`/plants/` shows 6 cards and 3 page numbers", "The search word stays when you change the page"],
    mistakes=[("Search is lost on page 2", "Use `{% querystring page=number %}` for the links."),
              ("`Invalid block tag 'querystring'`", "You need Django 5.1 or newer."),
              ("The list is empty after the change", "Loop over `page`, not `plants`.")],
    task=["Add a search box to the plants page.", "Search in the name, local name and plant type.", "Show 6 plants on each page.", "Add a confidence filter to the history page."],
    done=["?shape=heart shows only plants with heart leaves", "Search, filter and page number work together"],
    extra="Add a second dropdown to filter by leaf size.",
    quiz=[("Which method is used for a search form, GET or POST?", "GET, because it only reads data and the link can be shared."),
          ("What does plant_type__name__icontains do?", "It searches in the name of the linked plant type."),
          ("What does get_page do with page=9999?", "It returns the last page and does not crash.")])
