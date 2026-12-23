T = "analyzer/templates/analyzer/"

def code(o):
    V = "analyzer/views.py"
    o.replace(V, "from django.shortcuts", "from django.core.paginator import Paginator\nfrom django.db.models import Q\nfrom django.shortcuts")
    o.replace(V, '''    jobs = JobDescription.objects.visible_to(request.user)
    return render(request, "analyzer/job_list.html", {"jobs": jobs})
''', '''    jobs = JobDescription.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    if query:
        jobs = jobs.filter(
            Q(title__icontains=query)
            | Q(company__icontains=query)
            | Q(description__icontains=query)
        )
    page = Paginator(jobs, 4).get_page(request.GET.get("page"))
    return render(request, "analyzer/job_list.html", {"page": page, "query": query})
''')
    o.replace(V, '''    analyses = request.user.analyses.select_related("job", "resume")
    return render(request, "analyzer/analysis_list.html", {"analyses": analyses})
''', '''    analyses = request.user.analyses.select_related("job", "resume")
    level = request.GET.get("level", "")
    if level == "low":
        analyses = analyses.filter(score__lt=40)
    elif level == "medium":
        analyses = analyses.filter(score__gte=40, score__lt=70)
    elif level == "high":
        analyses = analyses.filter(score__gte=70)
    page = Paginator(analyses, 10).get_page(request.GET.get("page"))
    return render(request, "analyzer/analysis_list.html", {"page": page, "level": level})
''')
    o.write(T + "_pagination.html", '''
{% if page.paginator.num_pages > 1 %}
<nav class="mt-4" aria-label="Pages">
  <ul class="pagination">
    {% for number in page.paginator.page_range %}
    <li class="page-item {% if number == page.number %}active{% endif %}">
      <a class="page-link" href="{% querystring page=number %}">{{ number }}</a>
    </li>
    {% endfor %}
  </ul>
</nav>
{% endif %}
''')
    J, A = T + "job_list.html", T + "analysis_list.html"
    o.replace(J, '''<div class="row g-3">
  {% for job in jobs %}''', '''<form class="input-group mb-3" method="get">
  <input class="form-control" type="search" name="q" value="{{ query }}"
         placeholder="Search by title, company or skill" aria-label="Search jobs">
  <button class="btn btn-brand" type="submit">Search</button>
</form>

<div class="row g-3">
  {% for job in page %}''')
    o.replace(J, '''  {% endfor %}
</div>
{% endblock %}''', '''  {% endfor %}
</div>
{% include "analyzer/_pagination.html" %}
{% endblock %}''')
    o.replace(A, '''<div class="table-responsive">''', '''<form class="d-flex gap-2 mb-3" method="get">
  <select class="form-select w-auto" name="level" aria-label="Score filter">
    <option value="">All scores</option>
    <option value="low" {% if level == "low" %}selected{% endif %}>Below 40%</option>
    <option value="medium" {% if level == "medium" %}selected{% endif %}>40% to 69%</option>
    <option value="high" {% if level == "high" %}selected{% endif %}>70% and above</option>
  </select>
  <button class="btn btn-brand" type="submit">Filter</button>
</form>
<div class="table-responsive">''')
    o.replace(A, "in analyses %}", "in page %}")
    o.replace(A, "No results yet.", "No results found.")
    o.replace(A, '''  </table>
</div>
''', '''  </table>
</div>
{% include "analyzer/_pagination.html" %}
''')

LESSON = dict(
    title="Search, filters and pagination",
    goal="Help users find jobs and results quickly, even when there are hundreds.",
    outcomes=["Search in several fields", "Filter by score", "Split a long list into pages"],
    analogy="A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.",
    concepts=[("Query string", "The part of an address after `?`, such as `?q=python&page=2`."),
              ("icontains", "Finds text anywhere and ignores capital letters."),
              ("Paginator", "Django's tool that cuts a long list into pages.")],
    code=[("analyzer/views.py", "def job_list", 11, "Search and paginate", ["`|` between `Q` objects means OR.", "`get_page` also handles wrong page numbers safely."]),
          ("analyzer/views.py", 'level = request.GET', 7, "Filter by score", ["`__lt` means less than.", "`__gte` means greater than or equal to."]),
          ("analyzer/templates/analyzer/_pagination.html", "{% for number", 5, "Page links", ["`{% querystring %}` changes only the page number.", "The search word stays in the address."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py runserver"],
    open="http://127.0.0.1:8000/jobs/?q=python",
    build=["Read `q` from `request.GET` in `job_list`.", "Filter with `Q` objects.", "Use `Paginator` with 4 jobs per page.", "Create `_pagination.html`.", "Add a score filter to the history page."],
    expected=["Searching `python` shows only matching jobs", "`/jobs/` shows 4 jobs and page numbers below them", "The search word stays when you change the page"],
    mistakes=[("Search is lost on page 2", "Use `{% querystring page=number %}` for the links."),
              ("`Invalid block tag 'querystring'`", "You need Django 5.1 or newer."),
              ("The list is empty after the change", "Loop over `page`, not `jobs`.")],
    task=["Add a search box to the jobs page.", "Search in title, company and description.", "Show 4 jobs on each page.", "Add a score filter to the history page."],
    done=["?q=react shows only jobs with React", "Search and page number work together"],
    extra="Add a dropdown to sort jobs by newest or by title.",
    quiz=[("Which method is used for a search form, GET or POST?", "GET, because it only reads data and the link can be shared."),
          ("What does icontains do?", "It searches anywhere in the text and ignores upper/lower case."),
          ("What does get_page do with page=9999?", "It returns the last page and does not crash.")])
