from common import RUN, lesson, nav
from text import P

T = "lostfound/templates/lostfound/"

def code(o):
    V = "lostfound/views.py"
    o.replace(V, "from django.shortcuts import render\n", "from django.shortcuts import get_object_or_404, render\n\nfrom .models import Item\n")
    o.append(V, '''

def item_list(request):
    items = Item.objects.select_related("place")
    return render(request, "lostfound/item_list.html", {"items": items})


def item_detail(request, pk):
    item = get_object_or_404(Item, pk=pk)
    return render(request, "lostfound/item_detail.html", {"item": item})
''')
    o.replace("lostfound/urls.py", '''name="about"),
''', '''name="about"),
    path("items/", views.item_list, name="item_list"),
    path("items/<int:pk>/", views.item_detail, name="item_detail"),
''')
    o.write(T + "_kind.html", '''
<span class="badge {% if item.kind == 'lost' %}text-bg-danger{% else %}text-bg-success{% endif %}">
  {{ item.get_kind_display }}
</span>
''')
    o.write(T + "item_list.html", '''
{% extends "lostfound/base.html" %}

{% block title %}Items | Lost-and-Found{% endblock %}

{% block content %}
<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">Lost and found items</h1>
</div>

<div class="row g-3">
  {% for item in items %}
  <div class="col-md-6 col-lg-4">
    <div class="card h-100">
      <div class="card-body">
        {% include "lostfound/_kind.html" %}
        <h2 class="h5 mt-2 mb-1">{{ item.title }}</h2>
        <p class="text-secondary mb-2">{{ item.place }} | {{ item.date|date:"d M Y" }}</p>
        <p>{{ item.description|truncatewords:12 }}</p>
        <a href="{% url 'item_detail' item.pk %}">Read more</a>
      </div>
    </div>
  </div>
  {% empty %}
  <p>No items found.</p>
  {% endfor %}
</div>
{% endblock %}
''')
    o.write(T + "item_detail.html", '''
{% extends "lostfound/base.html" %}

{% block title %}{{ item.title }} | Lost-and-Found{% endblock %}

{% block content %}
<a href="{% url 'item_list' %}">Back to items</a>
<div class="card mt-3">
  <div class="card-body">
    {% include "lostfound/_kind.html" %}
    <h1 class="h3 mt-2">{{ item.title }}</h1>
    <p class="text-secondary">
      {{ item.get_category_display }} | {{ item.get_colour_display }} |
      {{ item.place }}, {{ item.place.area }} | {{ item.date|date:"d M Y" }}
    </p>
    {{ item.description|linebreaks }}
  </div>
</div>
{% endblock %}
''')
    nav(o, P, "Items", "item_list", login=False)
    o.replace(T + "home.html", '''href="{% url 'about' %}">How it works''', '''href="{% url 'item_list' %}">Browse items''')

LESSON = lesson(
    title="List and detail pages",
    goal="Read items from the database and show them on a list page and a detail page.",
    outcomes=["Read rows with the ORM", "Use a number in the URL", "Return a proper 404 page when nothing is found"],
    analogy="A list page is a menu card and a detail page is the full description of one dish. The dish number (pk) tells the kitchen which one you want.",
    concepts=[("ORM", "Django's way to talk to the database using Python, not SQL."),
              ("Primary key (pk)", "A unique number for every row."),
              ("404", "The web's answer for `this page does not exist`.")],
    code=[("lostfound/views.py", "def item_list", 8, "Two database views", ["`select_related` reads each item's place in the same query.", "`get_object_or_404` finds one item or shows a 404."]),
          ("lostfound/urls.py", 'path("items/"', 2, "A URL with a number", ["`<int:pk>` accepts only whole numbers.", "The number is passed to the view as `pk`."]),
          ("lostfound/templates/lostfound/item_list.html", "{% include", 5, "Show each item", ["`include` adds the small Lost or Found badge.", "`truncatewords:12` shows only the start.", "`{% url %}` builds the link with the item's number."])],
    open="http://127.0.0.1:8000/items/",
    build=["Write `item_list` and `item_detail` in `views.py`.", "Add two paths to `urls.py`.", "Create `_kind.html` for the coloured badge.", "Create `item_list.html` and `item_detail.html`.", "Add an Items link to the menu."],
    expected=["`/items/` shows ten item cards", "Lost items have a red badge and found items a green one", "`/items/999/` shows Page not found"],
    mistakes=[("The list is empty", "Run `python manage.py seed_demo`."),
              ("`NoReverseMatch`", "Pass the item number: `{% url 'item_detail' item.pk %}`."),
              ("The page shows `lost`, not `Lost`", "Use `item.get_kind_display` to print the readable name.")],
    task=["Create a page that lists all items from the database.", "Create a detail page for one item.", "Show a coloured badge for lost and found.", "Show a 404 when the item does not exist."],
    done=["All sample items are visible", "/items/999/ shows a 404 page"],
    extra="Show the total number of lost and found items beside the heading.",
    quiz=[("What does get_kind_display do?", "It prints the readable name of a choice, for example Lost."),
          ("Why use get_object_or_404?", "To show a 404 page instead of crashing when a row is missing."),
          ("When is {% empty %} used?", "When the list in a for loop has no items.")])
