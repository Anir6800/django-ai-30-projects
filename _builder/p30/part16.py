import kit
from kit import T, V
from text import K


def code(o):
    o = K.ops(o)
    kit.pagination(o)
    o.replace(V, "import Article, Report\n", "import Category, Article, Report\n")
    o.replace(V, '''    articles = Article.objects.visible_to(request.user)
    return render(request, "news/article_list.html", {"articles": articles})
''', '''    articles = Article.objects.visible_to(request.user).select_related("category")
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    if query:
        articles = articles.filter(Q(title__icontains=query) | Q(text__icontains=query))
    if category.isdecimal():
        articles = articles.filter(category=category)
    context = {
        "page": Paginator(articles, 4).get_page(request.GET.get("page")),
        "query": query, "category": category, "categories": Category.objects.all(),
    }
    return render(request, "news/article_list.html", context)
''')
    o.replace(V, '''    return render(request, "news/report_list.html", {"reports": reports})
''', '''    query = request.GET.get("q", "").strip()
    if query:
        reports = reports.filter(article__title__icontains=query)
    page = Paginator(reports, 10).get_page(request.GET.get("page"))
    return render(request, "news/report_list.html", {"page": page, "query": query})
''')
    L, H = T + "article_list.html", T + "report_list.html"
    o.replace(L, '''<div class="row g-3">
  {% for article in articles %}''', '''<form class="row g-2 mb-3" method="get">
  <div class="col-md-6">
    <input class="form-control" type="search" name="q" value="{{ query }}"
           placeholder="Search in titles and text" aria-label="Search articles">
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
  {% for article in page %}''')
    o.replace(L, '''  {% endfor %}
</div>
{% endblock %}''', '''  {% endfor %}
</div>
{% include "news/_pagination.html" %}
{% endblock %}''')
    o.replace(H, '''<div class="table-responsive">''', '''<form class="input-group mb-3" method="get">
  <input class="form-control" type="search" name="q" value="{{ query }}"
         placeholder="Search by article title" aria-label="Search reports">
  <button class="btn btn-brand" type="submit">Search</button>
</form>
<div class="table-responsive">''')
    o.replace(H, "in reports %}", "in page %}")
    o.replace(H, '''  </table>
</div>
''', '''  </table>
</div>
{% include "news/_pagination.html" %}
''')


LESSON = K.lesson(kit.L16,
    goal="Help users find an article by any word in it, even when there are hundreds.",
    outcomes=["Search in the title and the text", "Filter by category", "Split a long list into pages"],
    code=[(V, "query = request.GET", 6, "Search and filter", ["`|` between `Q` objects means OR.", "`isdecimal` ignores a wrong category number in the address."]),
          (V, '"page": Paginator', 2, "Send one page to the template", ["4 articles are shown on each page.", "`get_page` also handles wrong page numbers safely."]),
          kit.S_PAGES],
    open="http://127.0.0.1:8000/articles/?q=bus",
    build=["Read `q` and `category` from `request.GET`.", "Filter with `Q` objects.", "Use `Paginator` with 4 articles per page.", "Create `_pagination.html`.", "Add a search box to My reports too."],
    expected=["Searching `bus` shows only articles that contain it", "`/articles/` shows 4 articles and page numbers below them", "The filters stay when you change the page"],
    task=["Add a search box to the articles page.", "Add a dropdown for the category.", "Show 4 articles on each page.", "Add search and pages to My reports."],
    done=["?q=laboratory shows only the article about the air sensor", "Search, category and page number work together"],
    extra="Add a dropdown to sort articles by newest or by title.")
