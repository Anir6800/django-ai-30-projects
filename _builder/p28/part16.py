import kit
from text import k

def code(o):
    o = k.ops(o)
    V = "parking/views.py"
    kit.pagination(o)
    text = (o.root / V).read_text()
    old = text[text.index("def area_list"):text.index("def area_detail")]
    o.replace(V, old, '''def area_list(request):
    areas = ParkingArea.objects.select_related("owner")
    query = request.GET.get("q", "").strip()
    vehicle = request.GET.get("vehicle", "")
    if query:
        areas = areas.filter(Q(name__icontains=query) | Q(address__icontains=query))
    if vehicle in Vehicle.values:
        areas = areas.filter(slots__vehicle=vehicle).distinct()
    if request.GET.get("sort") == "price":
        areas = areas.order_by("price_per_hour", "name")
    page = Paginator(areas, 6).get_page(request.GET.get("page"))
    return render(request, "parking/area_list.html", {
        "page": page, "query": query, "vehicle": vehicle,
        "vehicles": Vehicle.choices, "sort": request.GET.get("sort", ""),
    })


''')
    o.replace(V, "import Booking, ParkingArea\n", "import Booking, ParkingArea, Vehicle\n")
    o.replace(V, '''.select_related("slot__area")
    return render(request, "parking/booking_list.html", {"bookings": bookings})
''', '''.select_related("slot__area")
    show = request.GET.get("show", "")
    now = timezone.now()
    if show == "coming":
        bookings = bookings.filter(cancelled=False, end__gt=now)
    elif show == "finished":
        bookings = bookings.filter(cancelled=False, end__lte=now)
    elif show == "cancelled":
        bookings = bookings.filter(cancelled=True)
    page = Paginator(bookings, 10).get_page(request.GET.get("page"))
    return render(request, "parking/booking_list.html", {
        "page": page, "show": show, "tabs": ["coming", "finished", "cancelled"],
    })
''')
    o.replace("@T@area_list.html", '''<div class="row g-3">''', '''<form class="row g-2 mb-3" method="get">
  <div class="col-md-5">
    <input class="form-control" type="search" name="q" value="{{ query }}"
           placeholder="Search by name or address" aria-label="Search parking areas">
  </div>
  <div class="col-md-3">
    <select class="form-select" name="vehicle" aria-label="Vehicle">
      <option value="">Car and bike</option>
      {% for value, label in vehicles %}
      <option value="{{ value }}" {% if value == vehicle %}selected{% endif %}>{{ label }}</option>
      {% endfor %}
    </select>
  </div>
  <div class="col-md-2">
    <select class="form-select" name="sort" aria-label="Sort">
      <option value="">By name</option>
      <option value="price" {% if sort == "price" %}selected{% endif %}>Lowest price</option>
    </select>
  </div>
  <div class="col-md-2"><button class="btn btn-brand w-100" type="submit">Search</button></div>
</form>

<div class="row g-3">''')
    B = "@T@booking_list.html"
    o.replace(B, '''<div class="table-responsive">''', '''<ul class="nav nav-pills mb-3">
  <li class="nav-item"><a class="nav-link {% if not show %}active{% endif %}" href="?">All</a></li>
  {% for tab in tabs %}
  <li class="nav-item"><a class="nav-link {% if tab == show %}active{% endif %}" href="?show={{ tab }}">{{ tab|title }}</a></li>
  {% endfor %}
</ul>
<div class="table-responsive">''')
    o.append("parking/static/parking/style.css", '''
.nav-pills .nav-link { color: var(--brand); }
.nav-pills .nav-link.active { background: var(--brand); color: white; }
''')
    o.replace(B, "in bookings %}", "in page %}")
    o.replace(B, "No bookings yet.", "No bookings found.")
    o.replace(B, '''  </table>
</div>
''', '''  </table>
</div>
{% include "parking/_pagination.html" %}
''')

LESSON = k.t(dict(
    title="Search, filters and pagination",
    goal="Help users find parking areas and bookings quickly, even when there are hundreds.",
    outcomes=["Search in several fields", "Filter and sort a list", "Split a long list into pages"],
    analogy="A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.",
    concepts=[("Query string", "The part of an address after `?`, such as `?q=mall&page=2`."),
              ("icontains", "Finds text anywhere and ignores capital letters."),
              ("Paginator", "Django's tool that cuts a long list into pages.")],
    code=[("parking/views.py", 'query = request.GET.get("q"', 9, "Search, filter and sort", ["`|` between `Q` objects means OR.", "`slots__vehicle` looks into the linked Slot table.", "`distinct` shows each area only once."]),
          ("parking/views.py", 'show = request.GET.get("show"', 9, "Filter bookings by time", ["The end time tells us if a booking is finished.", "`page=9999` is also safe with `get_page`."]),
          ("parking/templates/parking/_pagination.html", "{% for number", 5, "Page links", ["`{% querystring %}` changes only the page number.", "The search word stays in the address."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/areas/?q=garden",
    build=["Read `q`, `vehicle` and `sort` from `request.GET`.", "Filter with `Q` objects.", "Use `Paginator` with 6 areas per page.", "Create `_pagination.html`.", "Add Coming, Finished and Cancelled tabs to My bookings."],
    expected=["Searching `garden` shows only Lake Garden Parking", "`/areas/` shows 6 areas and page numbers below them", "The search word stays when you change the page"],
    mistakes=[("Search is lost on page 2", "Use `{% querystring page=number %}` for the links."),
              ("`Invalid block tag 'querystring'`", "You need Django 5.1 or newer."),
              ("One area is shown many times", "Add `.distinct()` after the slots filter.")],
    task=["Add a search box to the parking areas page.", "Add a dropdown for the vehicle and one for sorting.", "Show 6 areas on each page.", "Add tabs to the bookings page."],
    done=["?sort=price shows the cheapest area first", "Search and page number work together"],
    extra="Add a filter for the maximum price.",
    quiz=[("Which method is used for a search form, GET or POST?", "GET, because it only reads data and the link can be shared."),
          ("What does icontains do?", "It searches anywhere in the text and ignores upper/lower case."),
          ("What does get_page do with page=9999?", "It returns the last page and does not crash.")]))
