import kit
from text import k

def code(o):
    o = k.ops(o)
    V = "donors/views.py"
    kit.pagination(o)
    o.replace(V, '''.select_related("area")
    return render(request, "donors/donor_list.html", {"donors": donors})
''', '''.select_related("area")
    query = request.GET.get("q", "").strip()
    group = request.GET.get("group", "")
    if query:
        donors = donors.filter(
            Q(area__name__icontains=query) | Q(area__city__icontains=query)
        )
    if group:
        donors = donors.filter(blood_group=group)
    page = Paginator(donors, 9).get_page(request.GET.get("page"))
    return render(request, "donors/donor_list.html", {
        "page": page, "query": query, "group": group, "groups": BloodGroup.values,
    })
''')
    o.replace(V, "import Area, ContactRequest,", "import Area, BloodGroup, ContactRequest,")
    o.replace(V, '''    received = ContactRequest.objects.filter(donor__owner=request.user)
    return render(request, "donors/request_list.html", {
        "sent": sent.select_related("need", "donor"),
''', '''    received = ContactRequest.objects.filter(donor__owner=request.user)
    status = request.GET.get("status", "")
    if status:
        sent = sent.filter(status=status)
    sent = sent.select_related("need", "donor")
    page = Paginator(sent, 10).get_page(request.GET.get("page"))
    return render(request, "donors/request_list.html", {
        "page": page, "status": status, "statuses": ContactRequest.Status.choices,
''')
    o.replace("@T@donor_list.html", '''<div class="row g-3">''', '''<form class="row g-2 mb-3" method="get">
  <div class="col-md-6">
    <input class="form-control" type="search" name="q" value="{{ query }}"
           placeholder="Search by area or city" aria-label="Search donors">
  </div>
  <div class="col-md-4">
    <select class="form-select" name="group" aria-label="Blood group">
      <option value="">All blood groups</option>
      {% for name in groups %}
      <option {% if name == group %}selected{% endif %}>{{ name }}</option>
      {% endfor %}
    </select>
  </div>
  <div class="col-md-2"><button class="btn btn-brand w-100" type="submit">Search</button></div>
</form>

<div class="row g-3">''')
    R = "@T@request_list.html"
    o.replace(R, '''People I asked</h2>
''', '''People I asked</h2>
<form class="d-flex gap-2 mb-3" method="get">
  <select class="form-select w-auto" name="status" aria-label="Answer filter">
    <option value="">All answers</option>
    {% for value, label in statuses %}
    <option value="{{ value }}" {% if value == status %}selected{% endif %}>{{ label }}</option>
    {% endfor %}
  </select>
  <button class="btn btn-brand" type="submit">Filter</button>
</form>
''')
    o.replace(R, "in sent %}", "in page %}")
    o.replace(R, "You have not asked anyone yet.", "No requests found.")
    o.replace(R, '''  </table>
</div>
''', '''  </table>
</div>
{% include "donors/_pagination.html" %}
''')

LESSON = k.t(dict(
    title="Search, filters and pagination",
    goal="Help users find donors and requests quickly, even when there are hundreds.",
    outcomes=["Search in a linked table", "Filter by blood group and answer", "Split a long list into pages"],
    analogy="A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.",
    concepts=[("Query string", "The part of an address after `?`, such as `?q=naroda&page=2`."),
              ("Double underscore", "`area__name` means: go to the area and look at its name."),
              ("Paginator", "Django's tool that cuts a long list into pages.")],
    code=[("donors/views.py", 'query = request.GET.get("q"', 9, "Search and filter", ["`|` between `Q` objects means OR.", "`icontains` ignores capital letters.", "The search and the group filter work together."]),
          ("donors/views.py", 'status = request.GET', 5, "Filter requests by answer", ["An empty value means no filter.", "We show 10 requests on each page."]),
          ("donors/templates/donors/_pagination.html", "{% for number", 5, "Page links", ["`{% querystring %}` changes only the page number.", "The search word stays in the address."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/donors/?q=naroda",
    build=["Read `q` and `group` from `request.GET` in `donor_list`.", "Filter with `Q` objects.", "Use `Paginator` with 9 donors per page.", "Create `_pagination.html`.", "Add an answer filter to the Requests page."],
    expected=["Searching `naroda` shows only donors from Naroda", "`/donors/` shows 9 donors and page numbers below them", "The search word stays when you change the page"],
    mistakes=[("Choosing O+ finds nothing", "In an address, `+` means a space. A form writes it correctly as `%2B`."),
              ("`Invalid block tag 'querystring'`", "You need Django 5.1 or newer."),
              ("The list is empty after the change", "Loop over `page`, not `donors`.")],
    task=["Add a search box for area and city.", "Add a dropdown to filter by blood group.", "Show 9 donors on each page.", "Add an answer filter to the Requests page."],
    done=["?q=satellite shows only donors from Satellite", "Search and page number work together"],
    extra="Add a tick box that shows only donors who can donate today.",
    quiz=[("Which method is used for a search form, GET or POST?", "GET, because it only reads data and the link can be shared."),
          ("What does area__city mean in a filter?", "The city of the linked area."),
          ("What does get_page do with page=9999?", "It returns the last page and does not crash.")]))
