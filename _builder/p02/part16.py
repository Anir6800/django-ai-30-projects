from common import PAGINATION_HTML, lesson

T = "lostfound/templates/lostfound/"

def code(o):
    V = "lostfound/views.py"
    o.replace(V, "from django.http import", "from django.core.paginator import Paginator\nfrom django.db.models import Q\nfrom django.http import")
    o.replace(V, "import Claim, Item\n", "import CATEGORIES, KINDS, Claim, Item\n")
    o.replace(V, '''.select_related("place", "owner")
    return render(request, "lostfound/item_list.html", {"items": items})
''', '''.select_related("place", "owner")
    query = request.GET.get("q", "").strip()
    kind = request.GET.get("kind", "")
    category = request.GET.get("category", "")
    if query:
        items = items.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(place__name__icontains=query)
        )
    if kind:
        items = items.filter(kind=kind)
    if category:
        items = items.filter(category=category)
    context = {
        "page": Paginator(items, 6).get_page(request.GET.get("page")),
        "query": query, "kind": kind, "category": category,
        "kinds": KINDS, "categories": CATEGORIES,
    }
    return render(request, "lostfound/item_list.html", context)
''')
    o.replace(V, '''.select_related("item", "claimant")
    return render(request, "lostfound/claim_list.html", {"claims": claims})
''', '''.select_related("item", "claimant")
    status = request.GET.get("status", "")
    if status:
        claims = claims.filter(status=status)
    page = Paginator(claims, 10).get_page(request.GET.get("page"))
    context = {"page": page, "status": status, "statuses": Claim.STATUSES}
    return render(request, "lostfound/claim_list.html", context)
''')
    o.write(T + "_pagination.html", PAGINATION_HTML)
    L, C = T + "item_list.html", T + "claim_list.html"
    o.replace(L, '''<div class="row g-3">
  {% for item in items %}''', '''<form class="row g-2 mb-3" method="get">
  <div class="col-md-5"><input class="form-control" type="search" name="q" value="{{ query }}"
       placeholder="Search by name, detail or place" aria-label="Search items"></div>
  <div class="col-6 col-md-2">
    <select class="form-select" name="kind" aria-label="Lost or found">
      <option value="">Lost and found</option>
      {% for key, label in kinds %}<option value="{{ key }}" {% if key == kind %}selected{% endif %}>{{ label }}</option>{% endfor %}
    </select>
  </div>
  <div class="col-6 col-md-3">
    <select class="form-select" name="category" aria-label="Category">
      <option value="">All categories</option>
      {% for key, label in categories %}<option value="{{ key }}" {% if key == category %}selected{% endif %}>{{ label }}</option>{% endfor %}
    </select>
  </div>
  <div class="col-md-2 d-grid"><button class="btn btn-brand" type="submit">Search</button></div>
</form>

<div class="row g-3">
  {% for item in page %}''')
    o.replace(L, '''  {% endfor %}
</div>
{% endblock %}''', '''  {% endfor %}
</div>
{% include "lostfound/_pagination.html" %}
{% endblock %}''')
    o.replace(C, '''<div class="table-responsive">''', '''<form class="d-flex gap-2 mb-3" method="get">
  <select class="form-select w-auto" name="status" aria-label="Status">
    <option value="">All claims</option>
    {% for key, label in statuses %}<option value="{{ key }}" {% if key == status %}selected{% endif %}>{{ label }}</option>{% endfor %}
  </select>
  <button class="btn btn-brand" type="submit">Filter</button>
</form>
<div class="table-responsive">''')
    o.replace(C, "in claims %}", "in page %}")
    o.replace(C, "No claims yet.", "No claims found.")
    o.replace(C, '''  </table>
</div>
''', '''  </table>
</div>
{% include "lostfound/_pagination.html" %}
''')

LESSON = lesson(
    title="Search, filters and pagination",
    goal="Help users find an item quickly, even when there are hundreds.",
    outcomes=["Search in several fields", "Join filters for kind and category", "Split a long list into pages"],
    analogy="A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.",
    concepts=[("Query string", "The part of an address after `?`, such as `?q=keys&kind=found`."),
              ("icontains", "Finds text anywhere and ignores capital letters."),
              ("Paginator", "Django's tool that cuts a long list into pages.")],
    code=[("lostfound/views.py", "    if query:\n"[:13], 10, "Search and filter", ["`|` between `Q` objects means OR.", "`place__name` looks inside the linked Place table.", "Each filter makes the list smaller, so they work together."]),
          ("lostfound/views.py", '"page": Paginator', 3, "Six items on each page", ["`get_page` also handles wrong page numbers safely.", "The chosen values go back to the page, so the form remembers them."]),
          ("lostfound/templates/lostfound/_pagination.html", "{% for number", 5, "Page links", ["`{% querystring %}` changes only the page number.", "The search word and filters stay in the address."])],
    open="http://127.0.0.1:8000/items/?q=bag",
    build=["Read `q`, `kind` and `category` from `request.GET`.", "Filter with `Q` objects.", "Use `Paginator` with 6 items per page.", "Create `_pagination.html`.", "Add a status filter to the claims page."],
    expected=["Searching `gate` shows items found at the main gate", "Lost and Keys together show only lost keys", "The search word stays when you change the page"],
    mistakes=[("Search is lost on page 2", "Use `{% querystring page=number %}` for the links."),
              ("`Invalid block tag 'querystring'`", "You need Django 5.1 or newer."),
              ("The list is empty after the change", "Loop over `page`, not `items`.")],
    task=["Add a search box to the items page.", "Add dropdowns for lost/found and category.", "Show 6 items on each page.", "Add a status filter to the claims page."],
    done=["?q=umbrella shows only the umbrella", "Search, filters and page number work together"],
    extra="Add a filter for the place.",
    quiz=[("Which method is used for a search form, GET or POST?", "GET, because it only reads data and the link can be shared."),
          ("What does place__name__icontains do?", "It searches in the name of the linked place."),
          ("What does get_page do with page=9999?", "It returns the last page and does not crash.")])
