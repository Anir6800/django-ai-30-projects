import kit
from text import k

def code(o):
    o = k.ops(o)
    V = "pets/views.py"
    kit.pagination(o)
    text = (o.root / V).read_text()
    old = text[text.index("def pet_list"):text.index("def pet_detail")]
    o.replace(V, old, '''def pet_list(request):
    pets = Pet.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    species = request.GET.get("species", "")
    if query:
        pets = pets.filter(
            Q(name__icontains=query) | Q(breed__icontains=query) | Q(notes__icontains=query)
        )
    if species:
        pets = pets.filter(species=species)
    if request.GET.get("mine") and request.user.is_authenticated:
        pets = pets.filter(owner=request.user)
    page = Paginator(pets, 6).get_page(request.GET.get("page"))
    return render(request, "pets/pet_list.html", {
        "page": page, "query": query, "species": species,
        "species_list": Species.choices, "mine": request.GET.get("mine"),
    })


''')
    o.replace(V, "import CareLog, Pet, Reminder\n", "import CareLog, Kind, Pet, Reminder, Species\n")
    o.replace(V, '''    return render(request, "pets/history.html", {"logs": logs})
''', '''    kind = request.GET.get("kind", "")
    if kind:
        logs = logs.filter(kind=kind)
    page = Paginator(logs, 10).get_page(request.GET.get("page"))
    return render(request, "pets/history.html", {
        "page": page, "kind": kind, "kinds": Kind.choices,
    })
''')
    o.replace("@T@pet_list.html", '''<div class="row g-3">''', '''<form class="row g-2 mb-3 align-items-center" method="get">
  <div class="col-md-5">
    <input class="form-control" type="search" name="q" value="{{ query }}"
           placeholder="Search by name, breed or notes" aria-label="Search pets">
  </div>
  <div class="col-md-3">
    <select class="form-select" name="species" aria-label="Kind of pet">
      <option value="">All kinds</option>
      {% for value, label in species_list %}
      <option value="{{ value }}" {% if value == species %}selected{% endif %}>{{ label }}</option>
      {% endfor %}
    </select>
  </div>
  <div class="col-md-2">
    <label><input class="form-check-input" type="checkbox" name="mine" value="1" {% if mine %}checked{% endif %}> Only my pets</label>
  </div>
  <div class="col-md-2"><button class="btn btn-brand w-100" type="submit">Search</button></div>
</form>

<div class="row g-3">''')
    B = "@T@history.html"
    o.replace(B, '''<div class="table-responsive">''', '''<form class="d-flex gap-2 mb-3" method="get">
  <select class="form-select w-auto" name="kind" aria-label="Kind of work">
    <option value="">All work</option>
    {% for value, label in kinds %}
    <option value="{{ value }}" {% if value == kind %}selected{% endif %}>{{ label }}</option>
    {% endfor %}
  </select>
  <button class="btn btn-brand" type="submit">Filter</button>
</form>
<div class="table-responsive">''')
    o.replace(B, "in logs %}", "in page %}")
    o.replace(B, '''  </table>
</div>
''', '''  </table>
</div>
{% include "pets/_pagination.html" %}
''')

LESSON = k.t(dict(
    title="Search, filters and pagination",
    goal="Help users find pets and past work quickly, even when there are hundreds.",
    outcomes=["Search in several fields", "Combine filters", "Split a long list into pages"],
    analogy="A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.",
    concepts=[("Query string", "The part of an address after `?`, such as `?q=dog&page=2`."),
              ("icontains", "Finds text anywhere and ignores capital letters."),
              ("Paginator", "Django's tool that cuts a long list into pages.")],
    code=[("pets/views.py", 'query = request.GET.get("q"', 11, "Search and filter pets", ["`|` between `Q` objects means OR.", "Each filter makes the list smaller.", "We start from `visible_to`, so private pets stay private."]),
          ("pets/views.py", 'kind = request.GET.get("kind"', 4, "Filter the history", ["An empty value means no filter.", "`get_page` also handles wrong page numbers safely."]),
          ("pets/templates/pets/_pagination.html", "{% for number", 5, "Page links", ["`{% querystring %}` changes only the page number.", "The search word stays in the address."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/pets/?species=dog",
    build=["Read `q`, `species` and `mine` from `request.GET`.", "Filter with `Q` objects.", "Use `Paginator` with 6 pets per page.", "Create `_pagination.html`.", "Add a filter for the kind of work to the history page."],
    expected=["The filter Dog shows Bruno and Simba", "Page numbers appear when there are more than 6 pets", "The search word stays when you change the page"],
    mistakes=[("Search is lost on page 2", "Use `{% querystring page=number %}` for the links."),
              ("`Invalid block tag 'querystring'`", "You need Django 5.1 or newer."),
              ("Other users' pets appear in the search", "Start with `visible_to(request.user)`, not `objects.all()`.")],
    task=["Add a search box to the pets page.", "Add a filter for the kind of pet and one for my pets.", "Show 6 pets on each page.", "Add a filter to the history page."],
    done=["?q=labrador shows only Bruno", "Search and page number work together"],
    extra="Add sorting by age.",
    quiz=[("Which method is used for a search form, GET or POST?", "GET, because it only reads data and the link can be shared."),
          ("What does icontains do?", "It searches anywhere in the text and ignores upper/lower case."),
          ("What does get_page do with page=9999?", "It returns the last page and does not crash.")]))
