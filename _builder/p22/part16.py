from common import PAGINATION_HTML, lesson

T = "market/templates/market/"

def code(o):
    V = "market/views.py"
    o.replace(V, "from django.http import", "from django.core.paginator import Paginator\nfrom django.db.models import Q\nfrom django.http import")
    o.replace(V, "import Offer, Product, ProductPhoto\n", "import CONDITIONS, Category, Offer, Product, ProductPhoto\n")
    o.replace(V, '''    return render(request, "market/product_list.html", {"products": products})
''', '''    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    condition = request.GET.get("condition", "")
    max_price = request.GET.get("max_price", "")
    sort = request.GET.get("sort", "")
    products = products.exclude(status="sold")
    if query:
        products = products.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(area__icontains=query)
        )
    if category.isdecimal():
        products = products.filter(category_id=category)
    if condition:
        products = products.filter(condition=condition)
    if max_price.isdecimal():
        products = products.filter(price__lte=max_price)
    if sort == "price":
        products = products.order_by("price", "id")
    context = {
        "page": Paginator(products, 9).get_page(request.GET.get("page")),
        "query": query, "category": category, "condition": condition,
        "max_price": max_price, "sort": sort,
        "categories": Category.objects.all(), "conditions": CONDITIONS, "show_filters": True,
    }
    return render(request, "market/product_list.html", context)
''')
    o.replace(V, '''    context = {"products": products, "heading": "My products"}
''', '''    page = Paginator(products, 9).get_page(request.GET.get("page"))
    context = {"page": page, "heading": "My products"}
''')
    o.replace(V, '''    return render(request, "market/offer_list.html", {"offers": offers})
''', '''    status = request.GET.get("status", "")
    if status:
        offers = offers.filter(status=status)
    page = Paginator(offers, 10).get_page(request.GET.get("page"))
    context = {"page": page, "status": status, "statuses": Offer.STATUSES}
    return render(request, "market/offer_list.html", context)
''')
    o.write(T + "_pagination.html", PAGINATION_HTML)
    o.write(T + "_filters.html", '''
<form class="row g-2 mb-3" method="get">
  <div class="col-md-4"><input class="form-control" type="search" name="q" value="{{ query }}"
       placeholder="Search by title, detail or area" aria-label="Search products"></div>
  <div class="col-6 col-md-2">
    <select class="form-select" name="category" aria-label="Category">
      <option value="">All categories</option>
      {% for item in categories %}<option value="{{ item.pk }}" {% if category == item.pk|stringformat:"d" %}selected{% endif %}>{{ item }}</option>{% endfor %}
    </select>
  </div>
  <div class="col-6 col-md-2">
    <select class="form-select" name="condition" aria-label="Condition">
      <option value="">Any condition</option>
      {% for key, label in conditions %}<option value="{{ key }}" {% if key == condition %}selected{% endif %}>{{ label }}</option>{% endfor %}
    </select>
  </div>
  <div class="col-6 col-md-2"><input class="form-control" type="number" min="1" name="max_price" value="{{ max_price }}"
       placeholder="Max Rs" aria-label="Highest price"></div>
  <div class="col-6 col-md-2">
    <select class="form-select" name="sort" aria-label="Order">
      <option value="">Newest first</option>
      <option value="price" {% if sort == "price" %}selected{% endif %}>Lowest price</option>
    </select>
  </div>
  <div class="col-12"><button class="btn btn-brand" type="submit">Search</button>
    <a class="btn btn-link" href="{% url 'product_list' %}">Clear</a></div>
</form>
''')
    L, C = T + "product_list.html", T + "offer_list.html"
    o.replace(L, '''<div class="row g-3">
  {% for product in products %}''', '''{% if show_filters %}{% include "market/_filters.html" %}{% endif %}
<div class="row g-3">
  {% for product in page %}''')
    o.replace(L, '''  {% endfor %}
</div>
{% endblock %}''', '''  {% endfor %}
</div>
{% include "market/_pagination.html" %}
{% endblock %}''')
    o.replace(C, '''<div class="table-responsive">''', '''<form class="d-flex gap-2 mb-3" method="get">
  <select class="form-select w-auto" name="status" aria-label="Status">
    <option value="">All offers</option>
    {% for key, label in statuses %}<option value="{{ key }}" {% if key == status %}selected{% endif %}>{{ label }}</option>{% endfor %}
  </select>
  <button class="btn btn-brand" type="submit">Filter</button>
</form>
<div class="table-responsive">''')
    o.replace(C, "in offers %}", "in page %}")
    o.replace(C, "No offers yet.", "No offers found.")
    o.replace(C, '''  </table>
</div>
''', '''  </table>
</div>
{% include "market/_pagination.html" %}
''')

LESSON = lesson(
    title="Search, filters and pagination",
    goal="Help buyers find the right product by word, category, condition and price.",
    outcomes=["Search in several fields", "Use many filters together", "Split a long list into pages"],
    analogy="In a big shop you first go to the right floor, then to the right shelf, and then you look at the price tags. Each filter is one step like this.",
    concepts=[("Query string", "The part of an address after `?`, such as `?q=chair&max_price=2000`."),
              ("Lookups", "`price__lte` means lower than or equal, and `icontains` finds text anywhere."),
              ("Paginator", "Django's tool that cuts a long list into pages.")],
    code=[("market/views.py", '    if query:', 14, "Each filter makes the list smaller", ["`|` between `Q` objects means OR.", "`isdecimal()` ignores wrong values such as `abc`.", "An empty filter changes nothing."]),
          ("market/views.py", '    if sort == "price":', 4, "Order and pages", ["`order_by(\"price\")` puts the cheapest product first.", "`get_page` also handles wrong page numbers safely."]),
          ("market/templates/market/_pagination.html", "{% for number", 5, "Page links", ["`{% querystring %}` changes only the page number.", "The search word and filters stay in the address."])],
    open="http://127.0.0.1:8000/products/?q=bicycle",
    build=["Read the five values from `request.GET` in `product_list`.", "Filter one step after the other.", "Hide sold products.", "Use `Paginator` with 9 products per page.", "Create `_filters.html` and `_pagination.html`.", "Add a status filter to the offers page."],
    expected=["Searching `dadar` shows the products in that area", "Phones up to Rs 6000 shows two products", "The filters stay when you change the page"],
    mistakes=[("Search is lost on page 2", "Use `{% querystring page=number %}` for the links."),
              ("`Field 'id' expected a number but got 'abc'`", "Check the value with `isdecimal()` first."),
              ("The list is empty after the change", "Loop over `page`, not `products`.")],
    task=["Add a search box to the products page.", "Add filters for category, condition and highest price.", "Let the user sort by price.", "Show 9 products on each page.", "Add a status filter to the offers page."],
    done=["?max_price=1000 shows only cheap products", "Search, filters and page number work together"],
    extra="Add a checkbox to show only products with a photo.",
    quiz=[("Which method is used for a search form, GET or POST?", "GET, because it only reads data and the link can be shared."),
          ("What does price__lte=2000 mean?", "The price is 2000 or lower."),
          ("What does get_page do with page=9999?", "It returns the last page and does not crash.")])
