from common import L16, M16, PAGES_SNIP, pagination
from text import K


def code(o):
    o = K.ops(o)
    V = "outfits/views.py"
    o.replace(V, "from django.shortcuts", "from django.core.paginator import Paginator\nfrom django.shortcuts")
    o.replace(V, '''    items = ClothingItem.objects.visible_to(request.user)
    return render(request, "outfits/item_list.html", {"items": items})
''', '''    items = ClothingItem.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    kind = request.GET.get("kind", "")
    occasion = request.GET.get("occasion", "")
    whose = request.GET.get("whose", "")
    if query:
        items = items.filter(name__icontains=query)
    if kind in dict(KINDS):
        items = items.filter(kind=kind)
    if occasion in dict(OCCASIONS):
        items = items.filter(occasions__contains=occasion)
    if whose == "mine" and request.user.is_authenticated:
        items = items.filter(owner=request.user)
    page = Paginator(items, 6).get_page(request.GET.get("page"))
    filters = [
        ("kind", "All types", KINDS, kind),
        ("occasion", "All occasions", OCCASIONS, occasion),
        ("whose", "All clothes", [("mine", "Only my clothes")], whose),
    ]
    context = {"page": page, "query": query, "filters": filters}
    return render(request, "outfits/item_list.html", context)
''')
    o.replace(V, "import ClothingItem, Plan\n", "import KINDS, OCCASIONS, ClothingItem, Plan\n")
    o.replace(V, '''    return render(request, "outfits/plan_list.html", {"plans": plans})
''', '''    page = Paginator(plans, 10).get_page(request.GET.get("page"))
    return render(request, "outfits/plan_list.html", {"page": page})
''')
    pagination(o)
    R, H = "@T@item_list.html", "@T@plan_list.html"
    o.replace(R, '''<div class="row g-3">
  {% for item in items %}''', '''<form class="row g-2 mb-3" method="get">
  <div class="col-lg"><input class="form-control" type="search" name="q" value="{{ query }}"
       placeholder="Search by name" aria-label="Search clothes"></div>
  {% for name, all_label, choices, chosen in filters %}
  <div class="col-sm-4 col-lg-auto"><select class="form-select" name="{{ name }}" aria-label="{{ all_label }}">
    <option value="">{{ all_label }}</option>
    {% for value, label in choices %}
    <option value="{{ value }}" {% if value == chosen %}selected{% endif %}>{{ label }}</option>
    {% endfor %}
  </select></div>
  {% endfor %}
  <div class="col-lg-auto"><button class="btn btn-brand w-100" type="submit">Search</button></div>
</form>

<div class="row g-3">
  {% for item in page %}''')
    o.replace(R, '''  {% endfor %}
</div>
{% endblock %}''', '''  {% endfor %}
</div>
{% include "outfits/_pagination.html" %}
{% endblock %}''')
    o.replace(H, "in plans %}", "in page %}")
    o.replace(H, '''  </table>
</div>
''', '''  </table>
</div>
{% include "outfits/_pagination.html" %}
''')


LESSON = K.lesson(L16,
    goal="Help users find clothes by word, type, occasion and owner.",
    outcomes=["Search by a part of a name", "Combine filters", "Split a long list into pages"],
    analogy="In a big clothes shop you go to the men's or women's floor, then to the shirts, then to your size. Each step makes the choice smaller. Filters do the same.",
    code=[("outfits/views.py", "    if query:", 8, "Search and filter together", ["Each filter makes the list smaller.", "Only known words are used.", "Guests have no own clothes, so we check the login."]),
          ("outfits/views.py", "    page = Paginator(items", 6, "Pages and dropdowns", ["Each page has 6 items.", "One list describes all three dropdowns, so the HTML is written only once."]),
          PAGES_SNIP],
    open="http://127.0.0.1:8000/items/?kind=shoes",
    build=["Read `q`, `kind`, `occasion` and `whose` from `request.GET`.", "Add one `filter` for each value.", "Use `Paginator` with 6 items per page.", "Create `_pagination.html`.", "Add pages to the history too."],
    expected=["Searching `blue` shows four items", "`/items/` shows 6 items and page numbers below them", "The filters stay when you change the page"],
    mistakes=M16,
    task=["Add a search box to the wardrobe.", "Add filters for type, occasion and own clothes.", "Show 6 items on each page.", "Add pages to the history."],
    done=["?kind=shoes shows four pairs of shoes", "Search, filters and page number work together"],
    extra="Add a filter for rain-safe clothes.")
