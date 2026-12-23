from common import PAGINATION_HTML, lesson

T = "plantcare/templates/plantcare/"

def code(o):
    V = "plantcare/views.py"
    o.replace(V, "from django.http import", "from django.core.paginator import Paginator\nfrom django.db.models import Q\nfrom django.http import")
    o.replace(V, "import Checkup, Disease, LeafPhoto\n", "import SIGNS, Checkup, Disease, LeafPhoto\n")
    o.replace(V, '''.select_related("crop")
    return render(request, "plantcare/disease_list.html", {"diseases": diseases})
''', '''.select_related("crop")
    query = request.GET.get("q", "").strip()
    sign = request.GET.get("sign", "")
    if query:
        diseases = diseases.filter(
            Q(name__icontains=query)
            | Q(crop__name__icontains=query)
            | Q(crop__local_name__icontains=query)
        )
    if sign:
        diseases = diseases.filter(main_sign=sign)
    page = Paginator(diseases, 6).get_page(request.GET.get("page"))
    context = {"page": page, "query": query, "sign": sign, "signs": SIGNS}
    return render(request, "plantcare/disease_list.html", context)
''')
    o.replace(V, '''.select_related("leaf__crop")
    return render(request, "plantcare/checkup_list.html", {"checkups": checkups})
''', '''.select_related("leaf__crop")
    sign = request.GET.get("sign", "")
    if sign:
        checkups = checkups.filter(sign=sign)
    page = Paginator(checkups, 10).get_page(request.GET.get("page"))
    context = {"page": page, "sign": sign, "signs": Checkup.RESULTS}
    return render(request, "plantcare/checkup_list.html", context)
''')
    o.write(T + "_pagination.html", PAGINATION_HTML)
    L, C = T + "disease_list.html", T + "checkup_list.html"
    options = '''{% for key, label in signs %}<option value="{{ key }}" {% if key == sign %}selected{% endif %}>{{ label }}</option>{% endfor %}'''
    o.replace(L, '''<div class="row g-3">
  {% for disease in diseases %}''', f'''<form class="row g-2 mb-3" method="get">
  <div class="col-md-6"><input class="form-control" type="search" name="q" value="{{{{ query }}}}"
       placeholder="Search by disease or crop" aria-label="Search diseases"></div>
  <div class="col-md-4">
    <select class="form-select" name="sign" aria-label="Main sign">
      <option value="">All signs</option>
      {options}
    </select>
  </div>
  <div class="col-md-2 d-grid"><button class="btn btn-brand" type="submit">Search</button></div>
</form>

<div class="row g-3">
  {{% for disease in page %}}''')
    o.replace(L, '''  {% endfor %}
</div>
{% endblock %}''', '''  {% endfor %}
</div>
{% include "plantcare/_pagination.html" %}
{% endblock %}''')
    o.replace(C, '''<div class="table-responsive">''', f'''<form class="d-flex gap-2 mb-3" method="get">
  <select class="form-select w-auto" name="sign" aria-label="Result filter">
    <option value="">All results</option>
    {options}
  </select>
  <button class="btn btn-brand" type="submit">Filter</button>
</form>
<div class="table-responsive">''')
    o.replace(C, "in checkups %}", "in page %}")
    o.replace(C, "No results yet.", "No results found.")
    o.replace(C, '''  </table>
</div>
''', '''  </table>
</div>
{% include "plantcare/_pagination.html" %}
''')

LESSON = lesson(
    title="Search, filters and pagination",
    goal="Help users find a disease or an old result quickly, even when there are hundreds.",
    outcomes=["Search in several fields", "Filter by the main sign", "Split a long list into pages"],
    analogy="A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.",
    concepts=[("Query string", "The part of an address after `?`, such as `?q=tomato&sign=brown`."),
              ("icontains", "Finds text anywhere and ignores capital letters."),
              ("Paginator", "Django's tool that cuts a long list into pages.")],
    code=[("plantcare/views.py", "    if query:\n"[:13], 9, "Search and filter", ["`|` between `Q` objects means OR.", "`crop__local_name` finds a tomato disease with the word tamatar.", "Both filters work together."]),
          ("plantcare/views.py", "page = Paginator(diseases", 3, "Six diseases on each page", ["`get_page` also handles wrong page numbers safely.", "The chosen values go back to the page, so the form remembers them."]),
          ("plantcare/templates/plantcare/_pagination.html", "{% for number", 5, "Page links", ["`{% querystring %}` changes only the page number.", "The search word stays in the address."])],
    open="http://127.0.0.1:8000/diseases/?q=tomato",
    build=["Read `q` and `sign` from `request.GET` in `disease_list`.", "Filter with `Q` objects.", "Use `Paginator` with 6 diseases per page.", "Create `_pagination.html`.", "Add a result filter to the history page."],
    expected=["Searching `tamatar` shows the three tomato diseases", "`/diseases/` shows 6 cards and 3 page numbers", "The search word stays when you change the page"],
    mistakes=[("Search is lost on page 2", "Use `{% querystring page=number %}` for the links."),
              ("`Invalid block tag 'querystring'`", "You need Django 5.1 or newer."),
              ("The list is empty after the change", "Loop over `page`, not `diseases`.")],
    task=["Add a search box to the diseases page.", "Search in the disease name, crop name and local name.", "Show 6 diseases on each page.", "Add a result filter to the history page."],
    done=["?q=mango shows only mango diseases", "Search, filter and page number work together"],
    extra="Add a dropdown to filter by crop.",
    quiz=[("Which method is used for a search form, GET or POST?", "GET, because it only reads data and the link can be shared."),
          ("What does crop__name__icontains do?", "It searches in the name of the linked crop."),
          ("What does get_page do with page=9999?", "It returns the last page and does not crash.")])
