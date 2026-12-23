from common import lesson, nav
from text import P

T = "market/templates/market/"

def code(o):
    V = "market/views.py"
    o.write("market/services/fair_price.py", '''
"""Finds a fair price from similar items on our own website. No AI needed."""

MIN_ITEMS = 3


def weight(product, other):
    """Items that are more similar count more: from 1 to 4."""
    points = 1
    if other.condition == product.condition:
        points += 2
    if abs(other.age_years - product.age_years) <= 1:
        points += 1
    return points


def fair_price(product, others):
    """others: products of the same category. Returns None when there are too few."""
    others = list(others)
    if len(others) < MIN_ITEMS:
        return None
    # Example: price 6,000 and price when new 12,000 gives a share of 0.5.
    total = weights = 0
    for other in others:
        points = weight(product, other)
        total += points * other.price / other.original_price
        weights += points
    share = total / weights
    middle = share * product.original_price
    low, high = round_to_ten(middle * 0.9), round_to_ten(middle * 1.1)
    if product.price < low:
        verdict = "low"
    elif product.price > high:
        verdict = "high"
    else:
        verdict = "fair"
    return {"low": low, "high": high, "share": round(100 * share),
            "count": len(others), "verdict": verdict}


def round_to_ten(value):
    return round(value / 10) * 10
''')
    o.replace(V, "from .models import Product, ProductPhoto\n", "from .models import Product, ProductPhoto\nfrom .services.fair_price import fair_price\n")
    o.replace(V, "import get_object_or_404, redirect, render\n", "import get_object_or_404, redirect, render\nfrom django.views.decorators.http import require_POST\n")
    o.replace(V, '''    return render(request, "market/product_detail.html", {"product": product})
''', '''    similar = product.similar().select_related("category", "owner").prefetch_related("photos")
    context = {"product": product, "fair": fair_price(product, similar), "similar": similar[:3],
               "in_compare": product.pk in request.session.get("compare", [])}
    return render(request, "market/product_detail.html", context)
''')
    o.replace("market/models.py", '''        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title
''', '''        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title

    def similar(self):
        """Other products of the same category."""
        return Product.objects.filter(category=self.category).exclude(pk=self.pk)
''')
    o.append(V, '''

@require_POST
def compare_change(request, pk):
    """Adds a product to the compare list, or removes it. The list lives in the session."""
    product = get_object_or_404(Product, pk=pk)
    chosen = request.session.get("compare", [])
    if product.pk in chosen:
        chosen.remove(product.pk)
    elif len(chosen) < 3:
        chosen.append(product.pk)
    else:
        messages.error(request, "You can compare 3 products. Remove one first.")
    request.session["compare"] = chosen
    return redirect("compare")


def compare(request):
    chosen = request.session.get("compare", [])
    products = Product.objects.filter(pk__in=chosen).select_related("category")
    rows = [(product, fair_price(product, product.similar())) for product in products]
    return render(request, "market/compare.html", {"rows": rows})
''')
    o.replace("market/urls.py", '''    path("photos/<int:pk>/", ''', '''    path("products/<int:pk>/compare/", views.compare_change, name="compare_change"),
    path("compare/", views.compare, name="compare"),
    path("photos/<int:pk>/", ''')
    o.write(T + "_verdict.html", '''
{% if fair %}
<span class="badge {% if fair.verdict == 'fair' %}text-bg-success{% elif fair.verdict == 'low' %}text-bg-primary{% else %}text-bg-warning{% endif %}">
  {% if fair.verdict == "fair" %}Fair price{% elif fair.verdict == "low" %}Low price{% else %}High price{% endif %}
</span>
{% else %}<span class="badge text-bg-secondary">Not enough items</span>{% endif %}
''')
    D = T + "product_detail.html"
    o.replace(D, '''    {{ product.description|linebreaks }}
''', '''    <div class="alert alert-light border">
      {% include "market/_verdict.html" %}
      {% if fair %}
      <strong class="ms-1">Rs {{ fair.low|intcomma }} to {{ fair.high|intcomma }}</strong>
      <div class="small mt-1">
        {{ fair.count }} similar items cost about {{ fair.share }}% of their price when new.
        {% if fair.verdict == "low" %}This one is cheaper, so check carefully why.{% endif %}
      </div>
      {% else %}
      <span class="small ms-1">We need at least 3 similar items to find a fair price.</span>
      {% endif %}
    </div>
    {{ product.description|linebreaks }}
    <form method="post" action="{% url 'compare_change' product.pk %}" class="mb-3">
      {% csrf_token %}
      <button class="btn btn-outline-secondary btn-sm" type="submit">{% if in_compare %}Remove from compare{% else %}Add to compare{% endif %}</button>
    </form>
''')
    o.replace(D, '''  </div>
  </div>
</div>
{% endblock %}''', '''  </div>
  </div>
</div>

{% if similar %}
<h2 class="h5 mt-4">Similar items</h2>
<div class="row g-3">
  {% for product in similar %}
  <div class="col-md-4">
    <div class="card h-100"><div class="card-body">
      <a href="{% url 'product_detail' product.pk %}">{{ product.title }}</a>
      <div><strong>Rs {{ product.price|intcomma }}</strong>
        <span class="text-secondary small">{{ product.get_condition_display }}, {{ product.age_years }} y</span></div>
    </div></div>
  </div>
  {% endfor %}
</div>
{% endif %}
{% endblock %}''')
    o.write(T + "compare.html", '''
{% extends "market/base.html" %}
{% load humanize %}

{% block title %}Compare | Campus Bazaar{% endblock %}

{% block content %}
<h1 class="h3">Compare products</h1>
{% if rows %}
<div class="table-responsive">
  <table class="table bg-white align-middle compare-table">
    <tr><th></th>{% for product, fair in rows %}<td>{% include "market/_photo.html" %}
      <a class="fw-semibold" href="{% url 'product_detail' product.pk %}">{{ product.title }}</a></td>{% endfor %}</tr>
    <tr><th>Price</th>{% for product, fair in rows %}<td class="fs-5 fw-semibold">Rs {{ product.price|intcomma }}</td>{% endfor %}</tr>
    <tr><th>Price check</th>{% for product, fair in rows %}<td>{% include "market/_verdict.html" %}
      {% if fair %}<div class="small">Rs {{ fair.low|intcomma }} to {{ fair.high|intcomma }}</div>{% endif %}</td>{% endfor %}</tr>
    <tr><th>Price when new</th>{% for product, fair in rows %}<td>Rs {{ product.original_price|intcomma }}</td>{% endfor %}</tr>
    <tr><th>Condition</th>{% for product, fair in rows %}<td>{{ product.get_condition_display }}</td>{% endfor %}</tr>
    <tr><th>Age</th>{% for product, fair in rows %}<td>{{ product.age_years }} year{{ product.age_years|pluralize }}</td>{% endfor %}</tr>
    <tr><th>Area</th>{% for product, fair in rows %}<td>{{ product.area }}</td>{% endfor %}</tr>
    <tr><th></th>{% for product, fair in rows %}<td>
      <form method="post" action="{% url 'compare_change' product.pk %}">{% csrf_token %}
        <button class="btn btn-outline-danger btn-sm" type="submit">Remove</button></form></td>{% endfor %}</tr>
  </table>
</div>
{% else %}
<p>Nothing to compare yet. Open a product and click Add to compare.</p>
{% endif %}
<a class="btn btn-outline-secondary" href="{% url 'product_list' %}">Browse products</a>
{% endblock %}
''')
    o.append("market/static/market/style.css", '''
.compare-table th { width: 130px; }
.compare-table td { width: 29%; min-width: 190px; }
.compare-table .product-photo { height: 130px; object-fit: contain; background: #e2e8f0; border-radius: 8px; margin-bottom: 8px; }
''')
    nav(o, P, "Compare", "compare", login=False)

LESSON = lesson(
    title="Main logic: fair price and compare",
    goal="Find a fair price from similar items and compare up to three products side by side.",
    outcomes=["Calculate a weighted average", "Explain a result to the user", "Keep a small list in the session"],
    analogy="Before you sell your bicycle, you ask what others paid. You trust a friend with a similar bicycle more than one with a very old bicycle. Our weights do the same.",
    concepts=[("Share", "The price now divided by the price when new. 6,000 of 12,000 is a share of 50%."),
              ("Weighted average", "An average where similar items count more than others."),
              ("Session", "A small store for one visitor. It works even without login.")],
    code=[("market/services/fair_price.py", "def weight", 8, "Who counts more?", ["Every item of the category counts at least 1.", "The same condition adds 2 and a similar age adds 1."]),
          ("market/services/fair_price.py", "    total = ", 8, "From share to price", ["We add share times weight and divide by all weights.", "Then we use the new price of our own product.", "The fair range is 10% below and above the middle."]),
          ("market/views.py", "    if product.pk in chosen:", 7, "At most three products", ["A second click removes the product again.", "Save the list back to the session, or Django does not notice the change."])],
    open="http://127.0.0.1:8000/products/",
    build=["Write `services/fair_price.py`.", "Add the `similar` method to `Product`.", "Show the range and the verdict on the detail page.", "Write the `compare_change` and `compare` views.", "Create `compare.html` and `_verdict.html`.", "Add Compare to the menu."],
    expected=["`Gear bicycle, 26 inch` shows a fair price range and the badge Fair price", "The compare page shows up to three products in columns", "A fourth product gives a friendly message"],
    mistakes=[("`ZeroDivisionError`", "The price when new must be at least 1. Keep the validator in the model."),
              ("The compare list does not change", "Write the list back: `request.session[\"compare\"] = chosen`."),
              ("The product compares with itself", "Use `.exclude(pk=self.pk)`.")],
    task=["Find other products of the same category.", "Calculate the average share with weights.", "Show the fair range and the words low, fair or high.", "Let a visitor compare up to three products."],
    done=["The fair range is visible on every sample product", "Compare works without login"],
    extra="Add the town or area to the weights, because prices are different in each city.",
    quiz=[("Why do we use the share and not only the price?", "A costly phone and a cheap phone lose value in a similar way, but their prices are far apart."),
          ("Why do we need at least three items?", "One or two prices can be very unusual."),
          ("Where is the compare list saved?", "In the session of the visitor.")])
