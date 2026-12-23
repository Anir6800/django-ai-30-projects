import kit
from kit import T, V
from text import K


def code(o):
    o = K.ops(o)
    kit.pagination(o)
    o.replace(V, "import Document, Summary\n", "import Category, Document, Summary\n")
    o.replace(V, '''    documents = Document.objects.visible_to(request.user)
    return render(request, "docs/document_list.html", {"documents": documents})
''', '''    documents = Document.objects.visible_to(request.user).select_related("category")
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    if query:
        documents = documents.filter(Q(title__icontains=query) | Q(text__icontains=query))
    if category.isdecimal():
        documents = documents.filter(category=category)
    context = {
        "page": Paginator(documents, 4).get_page(request.GET.get("page")),
        "query": query, "category": category, "categories": Category.objects.all(),
    }
    return render(request, "docs/document_list.html", context)
''')
    o.replace(V, '''    return render(request, "docs/summary_list.html", {"summaries": summaries})
''', '''    query = request.GET.get("q", "").strip()
    if query:
        summaries = summaries.filter(document__title__icontains=query)
    page = Paginator(summaries, 10).get_page(request.GET.get("page"))
    return render(request, "docs/summary_list.html", {"page": page, "query": query})
''')
    L, H = T + "document_list.html", T + "summary_list.html"
    o.replace(L, '''<div class="row g-3">
  {% for document in documents %}''', '''<form class="row g-2 mb-3" method="get">
  <div class="col-md-6">
    <input class="form-control" type="search" name="q" value="{{ query }}"
           placeholder="Search in titles and text" aria-label="Search documents">
  </div>
  <div class="col-8 col-md-4">
    <select class="form-select" name="category" aria-label="Category">
      <option value="">All categories</option>
      {% for item in categories %}
      <option value="{{ item.pk }}" {% if category == item.pk|stringformat:"s" %}selected{% endif %}>{{ item }}</option>
      {% endfor %}
    </select>
  </div>
  <div class="col-4 col-md-2"><button class="btn btn-brand w-100" type="submit">Search</button></div>
</form>

<div class="row g-3">
  {% for document in page %}''')
    o.replace(L, '''  {% endfor %}
</div>
{% endblock %}''', '''  {% endfor %}
</div>
{% include "docs/_pagination.html" %}
{% endblock %}''')
    o.replace(H, '''<div class="table-responsive">''', '''<form class="input-group mb-3" method="get">
  <input class="form-control" type="search" name="q" value="{{ query }}"
         placeholder="Search by document title" aria-label="Search summaries">
  <button class="btn btn-brand" type="submit">Search</button>
</form>
<div class="table-responsive">''')
    o.replace(H, "in summaries %}", "in page %}")
    o.replace(H, '''  </table>
</div>
''', '''  </table>
</div>
{% include "docs/_pagination.html" %}
''')


LESSON = K.lesson(kit.L16,
    goal="Help users find a document by any word in it, even when there are hundreds.",
    outcomes=["Search in the title and the text", "Filter by category", "Split a long list into pages"],
    code=[(V, "query = request.GET", 6, "Search and filter", ["`|` between `Q` objects means OR.", "`isdecimal` ignores a wrong category number in the address."]),
          (V, '"page": Paginator', 2, "Send one page to the template", ["4 documents are shown on each page.", "`get_page` also handles wrong page numbers safely."]),
          kit.S_PAGES],
    open="http://127.0.0.1:8000/documents/?q=plastic",
    build=["Read `q` and `category` from `request.GET`.", "Filter with `Q` objects.", "Use `Paginator` with 4 documents per page.", "Create `_pagination.html`.", "Add a search box to My summaries too."],
    expected=["Searching `plastic` shows only documents that contain it", "`/documents/` shows 4 documents and page numbers below them", "The filters stay when you change the page"],
    task=["Add a search box to the documents page.", "Add a dropdown for the category.", "Show 4 documents on each page.", "Add search and pages to My summaries."],
    done=["?q=inverter shows only the document about solar panels", "Search, category and page number work together"],
    extra="Add a dropdown to sort documents by newest or by title.")
