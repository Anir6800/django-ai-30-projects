from common import lesson, nav
from text import P

T = "market/templates/market/"

def code(o):
    V = "market/views.py"
    o.replace(V, "from django.shortcuts import render\n", "from django.shortcuts import get_object_or_404, render\n\nfrom .models import Product\n")
    o.append(V, '''

def product_list(request):
    products = Product.objects.select_related("category")
    return render(request, "market/product_list.html", {"products": products})


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, "market/product_detail.html", {"product": product})
''')
    o.replace("market/urls.py", '''name="about"),
''', '''name="about"),
    path("products/", views.product_list, name="product_list"),
    path("products/<int:pk>/", views.product_detail, name="product_detail"),
''')
    o.write(T + "product_list.html", '''
{% extends "market/base.html" %}
{% load humanize %}

{% block title %}Products | Campus Bazaar{% endblock %}

{% block content %}
<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">Products</h1>
</div>

<div class="row g-3">
  {% for product in products %}
  <div class="col-md-6 col-lg-4">
    <div class="card h-100">
      <div class="card-body">
        <span class="badge text-bg-light border">{{ product.category }}</span>
        <span class="badge text-bg-light border">{{ product.get_condition_display }}</span>
        <h2 class="h5 mt-2 mb-1">{{ product.title }}</h2>
        <p class="fs-5 fw-semibold mb-1">Rs {{ product.price|intcomma }}</p>
        <p class="text-secondary mb-2">{{ product.area }}</p>
        <a href="{% url 'product_detail' product.pk %}">View details</a>
      </div>
    </div>
  </div>
  {% empty %}
  <p>No products found.</p>
  {% endfor %}
</div>
{% endblock %}
''')
    o.write(T + "product_detail.html", '''
{% extends "market/base.html" %}
{% load humanize %}

{% block title %}{{ product.title }} | Campus Bazaar{% endblock %}

{% block content %}
<a href="{% url 'product_list' %}">Back to products</a>
<div class="card mt-3">
  <div class="card-body">
    <span class="badge text-bg-light border">{{ product.category }}</span>
    <span class="badge text-bg-light border">{{ product.get_condition_display }}</span>
    <h1 class="h3 mt-2">{{ product.title }}</h1>
    <p class="fs-3 fw-semibold mb-1">Rs {{ product.price|intcomma }}</p>
    <p class="text-secondary">
      Price when new: Rs {{ product.original_price|intcomma }} |
      {% if product.age_years %}
      {{ product.age_years }} year{{ product.age_years|pluralize }} old
      {% else %}Less than 1 year old{% endif %} |
      {{ product.area }}
    </p>
    {{ product.description|linebreaks }}
  </div>
</div>
{% endblock %}
''')
    o.replace("config/settings.py", "    'django.contrib.staticfiles',\n", "    'django.contrib.staticfiles',\n    'django.contrib.humanize',\n")
    nav(o, P, "Products", "product_list", login=False)
    o.replace(T + "home.html", '''href="{% url 'about' %}">How it works''', '''href="{% url 'product_list' %}">Browse products''')

LESSON = lesson(
    title="List and detail pages",
    goal="Read products from the database and show them on a list page and a detail page.",
    outcomes=["Read rows with the ORM", "Use a number in the URL", "Return a proper 404 page when nothing is found"],
    analogy="A list page is a menu card and a detail page is the full description of one dish. The dish number (pk) tells the kitchen which one you want.",
    concepts=[("ORM", "Django's way to talk to the database using Python, not SQL."),
              ("Primary key (pk)", "A unique number for every row."),
              ("404", "The web's answer for `this page does not exist`.")],
    code=[("market/views.py", "def product_list", 8, "Two database views", ["`select_related` reads each product and its category in one query.", "`get_object_or_404` finds one product or shows a 404."]),
          ("market/urls.py", 'path("products/"', 2, "A URL with a number", ["`<int:pk>` accepts only whole numbers.", "The number is passed to the view as `pk`."]),
          ("market/templates/market/product_detail.html", '    <p class="fs-3', 8, "Easy to read numbers", ["`intcomma` writes 12000 as 12,000.", "It needs `django.contrib.humanize` in `INSTALLED_APPS`.", "`pluralize` adds the s in years."])],
    open="http://127.0.0.1:8000/products/",
    build=["Write `product_list` and `product_detail` in `views.py`.", "Add two paths to `urls.py`.", "Add `django.contrib.humanize` to `INSTALLED_APPS`.", "Create the list and detail templates.", "Add a Products link to the menu."],
    expected=["`/products/` shows 20 product cards", "Prices have a comma, such as Rs 7,500", "`/products/999/` shows Page not found"],
    mistakes=[("The list is empty", "Run `python manage.py seed_demo`."),
              ("`'humanize' is not a registered tag library`", "Add `django.contrib.humanize` to `INSTALLED_APPS`."),
              ("`NoReverseMatch`", "Pass the number: `{% url 'product_detail' product.pk %}`.")],
    task=["Create a page that lists all products from the database.", "Create a detail page with both prices, the age and the area.", "Do not show the contact on any page.", "Show a 404 when the product does not exist."],
    done=["All sample products are visible", "/products/999/ shows a 404 page"],
    extra="Show how much money the buyer saves compared with the new price.",
    quiz=[("What does select_related do?", "It reads the linked category in the same query, so the page is faster."),
          ("Why use get_object_or_404?", "To show a 404 page instead of crashing when a row is missing."),
          ("Why do we not show the contact now?", "Anyone on the internet could collect phone numbers.")])
