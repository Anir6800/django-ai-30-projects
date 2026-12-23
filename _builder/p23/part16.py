import kit
from text import k

def code(o):
    o = k.ops(o)
    V = "services_app/views.py"
    o.replace(V, "from django.db.models import Q\nfrom django.shortcuts", "from django.shortcuts")
    kit.pagination(o)
    text = (o.root / V).read_text()
    old = text[text.index("def provider_list"):text.index("def provider_detail")]
    o.replace(V, old, '''def provider_list(request):
    providers = Provider.objects.select_related("area", "owner").prefetch_related("reviews")
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    if query:
        providers = providers.filter(
            Q(name__icontains=query)
            | Q(about__icontains=query)
            | Q(area__name__icontains=query)
        )
    if category:
        providers = providers.filter(category=category)
    if request.GET.get("sort") == "price":
        providers = providers.order_by("rate")
    page = Paginator(providers, 9).get_page(request.GET.get("page"))
    return render(request, "services_app/provider_list.html", {
        "page": page, "query": query, "category": category,
        "categories": Category.choices, "sort": request.GET.get("sort", ""),
    })


''')
    o.replace(V, "import Booking, Provider\n", "import Booking, Category, Provider\n")
    o.replace(V, '''.select_related("provider", "customer")
    return render(request, "services_app/booking_list.html", {"bookings": bookings})
''', '''.select_related("provider", "customer")
    status = request.GET.get("status", "")
    if status:
        bookings = bookings.filter(status=status)
    page = Paginator(bookings, 10).get_page(request.GET.get("page"))
    return render(request, "services_app/booking_list.html", {
        "page": page, "status": status, "statuses": Booking.Status.choices,
    })
''')
    o.replace("@T@provider_list.html", '''<div class="row g-3">''', '''<form class="row g-2 mb-3" method="get">
  <div class="col-md-5">
    <input class="form-control" type="search" name="q" value="{{ query }}"
           placeholder="Search by name, work or area" aria-label="Search providers">
  </div>
  <div class="col-md-3">
    <select class="form-select" name="category" aria-label="Service">
      <option value="">All services</option>
      {% for value, label in categories %}
      <option value="{{ value }}" {% if value == category %}selected{% endif %}>{{ label }}</option>
      {% endfor %}
    </select>
  </div>
  <div class="col-md-2">
    <select class="form-select" name="sort" aria-label="Sort">
      <option value="">Normal order</option>
      <option value="price" {% if sort == "price" %}selected{% endif %}>Lowest price</option>
    </select>
  </div>
  <div class="col-md-2"><button class="btn btn-brand w-100" type="submit">Search</button></div>
</form>

<div class="row g-3">''')
    B = "@T@booking_list.html"
    o.replace(B, '''<div class="table-responsive">''', '''<form class="d-flex gap-2 mb-3" method="get">
  <select class="form-select w-auto" name="status" aria-label="Status filter">
    <option value="">All bookings</option>
    {% for value, label in statuses %}
    <option value="{{ value }}" {% if value == status %}selected{% endif %}>{{ label }}</option>
    {% endfor %}
  </select>
  <button class="btn btn-brand" type="submit">Filter</button>
</form>
<div class="table-responsive">''')
    o.replace(B, "in bookings %}", "in page %}")
    o.replace(B, "No bookings yet.", "No bookings found.")
    o.replace(B, '''  </table>
</div>
''', '''  </table>
</div>
{% include "services_app/_pagination.html" %}
''')

LESSON = k.t(dict(
    title="Search, filters and pagination",
    goal="Help users find providers and bookings quickly, even when there are hundreds.",
    outcomes=["Search in several fields", "Filter and sort a list", "Split a long list into pages"],
    analogy="A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.",
    concepts=[("Query string", "The part of an address after `?`, such as `?q=laptop&page=2`."),
              ("icontains", "Finds text anywhere and ignores capital letters."),
              ("Paginator", "Django's tool that cuts a long list into pages.")],
    code=[("services_app/views.py", 'query = request.GET.get("q"', 12, "Search, filter and sort", ["`|` between `Q` objects means OR.", "`area__name` looks into the linked Area table.", "`order_by(\"rate\")` puts the lowest price first."]),
          ("services_app/views.py", 'status = request.GET.get("status"', 4, "Filter bookings by status", ["An empty value means no filter.", "`get_page` also handles wrong page numbers safely."]),
          ("services_app/templates/services_app/_pagination.html", "{% for number", 5, "Page links", ["`{% querystring %}` changes only the page number.", "The search word stays in the address."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/providers/?q=laptop",
    build=["Read `q`, `category` and `sort` from `request.GET`.", "Filter with `Q` objects.", "Use `Paginator` with 9 providers per page.", "Create `_pagination.html`.", "Add a status filter to the bookings page."],
    expected=["Searching `laptop` shows only two providers", "`/providers/` shows 9 providers and page numbers below them", "The search word stays when you change the page"],
    mistakes=[("Search is lost on page 2", "Use `{% querystring page=number %}` for the links."),
              ("`Invalid block tag 'querystring'`", "You need Django 5.1 or newer."),
              ("The list is empty after the change", "Loop over `page`, not `providers`.")],
    task=["Add a search box to the providers page.", "Add a dropdown for the category and one for sorting.", "Show 9 providers on each page.", "Add a status filter to the bookings page."],
    done=["?q=wiring shows only providers who do wiring", "Search and page number work together"],
    extra="Add sorting by years of experience.",
    quiz=[("Which method is used for a search form, GET or POST?", "GET, because it only reads data and the link can be shared."),
          ("What does icontains do?", "It searches anywhere in the text and ignores upper/lower case."),
          ("What does get_page do with page=9999?", "It returns the last page and does not crash.")]))
