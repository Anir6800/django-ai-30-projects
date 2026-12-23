import kit
from text import k

def code(o):
    o = k.ops(o)
    V = "travel/views.py"
    kit.pagination(o)
    o.replace(V, '''    places = Place.objects.visible_to(request.user)
    return render(request, "travel/place_list.html", {"places": places})
''', '''    places = Place.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    interest = request.GET.get("interest", "")
    if query:
        places = places.filter(
            Q(name__icontains=query)
            | Q(city__icontains=query)
            | Q(about__icontains=query)
        )
    if interest:
        places = places.filter(interest=interest)
    page = Paginator(places, 9).get_page(request.GET.get("page"))
    return render(request, "travel/place_list.html", {
        "page": page, "query": query, "interest": interest, "interests": Interest.choices,
    })
''')
    o.replace(V, "import Place, Plan, Trip\n", "import Interest, Place, Plan, Trip\n")
    o.replace(V, '''.select_related("trip")
    return render(request, "travel/plan_list.html", {"plans": plans})
''', '''.select_related("trip")
    city = request.GET.get("city", "")
    cities = sorted(set(plans.values_list("trip__city", flat=True)))
    if city:
        plans = plans.filter(trip__city=city)
    page = Paginator(plans, 10).get_page(request.GET.get("page"))
    return render(request, "travel/plan_list.html", {"page": page, "city": city, "cities": cities})
''')
    o.replace("@T@place_list.html", '''<div class="row g-3">''', '''<form class="row g-2 mb-3" method="get">
  <div class="col-md-6">
    <input class="form-control" type="search" name="q" value="{{ query }}"
           placeholder="Search by name, city or word" aria-label="Search places">
  </div>
  <div class="col-md-4">
    <select class="form-select" name="interest" aria-label="Interest">
      <option value="">All interests</option>
      {% for value, label in interests %}
      <option value="{{ value }}" {% if value == interest %}selected{% endif %}>{{ label }}</option>
      {% endfor %}
    </select>
  </div>
  <div class="col-md-2"><button class="btn btn-brand w-100" type="submit">Search</button></div>
</form>

<div class="row g-3">''')
    L = "@T@plan_list.html"
    o.replace(L, '''<div class="table-responsive">''', '''<form class="d-flex gap-2 mb-3" method="get">
  <select class="form-select w-auto" name="city" aria-label="City filter">
    <option value="">All cities</option>
    {% for name in cities %}
    <option {% if name == city %}selected{% endif %}>{{ name }}</option>
    {% endfor %}
  </select>
  <button class="btn btn-brand" type="submit">Filter</button>
</form>
<div class="table-responsive">''')
    o.replace(L, "in plans %}", "in page %}")
    o.replace(L, "No plans yet.", "No plans found.")
    o.replace(L, '''  </table>
</div>
''', '''  </table>
</div>
{% include "travel/_pagination.html" %}
''')

LESSON = k.t(dict(
    title="Search, filters and pagination",
    goal="Help users find places and old plans quickly, even when there are hundreds.",
    outcomes=["Search in several fields", "Filter by interest and city", "Split a long list into pages"],
    analogy="A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.",
    concepts=[("Query string", "The part of an address after `?`, such as `?q=fort&page=2`."),
              ("icontains", "Finds text anywhere and ignores capital letters."),
              ("Paginator", "Django's tool that cuts a long list into pages.")],
    code=[("travel/views.py", "def place_list", 16, "Search, filter and paginate", ["`|` between `Q` objects means OR.", "The two filters work together.", "`get_page` also handles wrong page numbers safely."]),
          ("travel/views.py", 'city = request.GET.get("city", "")', 5, "Filter plans by city", ["The list of cities comes from the user's own plans.", "An empty value means no filter."]),
          ("travel/templates/travel/_pagination.html", "{% for number", 5, "Page links", ["`{% querystring %}` changes only the page number.", "The search word stays in the address."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/places/?q=jaipur",
    build=["Read `q` and `interest` from `request.GET` in `place_list`.", "Filter with `Q` objects.", "Use `Paginator` with 9 places per page.", "Create `_pagination.html`.", "Add a city filter to the My plans page."],
    expected=["Searching `jaipur` shows its 8 places", "`/places/` shows 9 places and page numbers below them", "The search word stays when you change the page"],
    mistakes=[("Search is lost on page 2", "Use `{% querystring page=number %}` for the links."),
              ("`Invalid block tag 'querystring'`", "You need Django 5.1 or newer."),
              ("The list is empty after the change", "Loop over `page`, not `places`.")],
    task=["Add a search box to the places page.", "Add a dropdown to filter by interest.", "Show 9 places on each page.", "Add a city filter to the My plans page."],
    done=["?q=fort shows only places with fort", "Search and page number work together"],
    extra="Add a dropdown to sort places by ticket price.",
    quiz=[("Which method is used for a search form, GET or POST?", "GET, because it only reads data and the link can be shared."),
          ("What does icontains do?", "It searches anywhere in the text and ignores upper/lower case."),
          ("What does get_page do with page=9999?", "It returns the last page and does not crash.")]))
