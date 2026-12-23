import kit
from kit import T, V
from text import K


def code(o):
    o = K.ops(o)
    kit.pagination(o)
    o.replace(V, "import Interview, Question\n", "import Interview, Question, Role\n")
    o.replace(V, '''    questions = Question.objects.visible_to(request.user)
    return render(request, "interview/question_list.html", {"questions": questions})
''', '''    questions = Question.objects.visible_to(request.user).select_related("role")
    query = request.GET.get("q", "").strip()
    role, level = request.GET.get("role", ""), request.GET.get("level", "")
    if query:
        questions = questions.filter(
            Q(text__icontains=query) | Q(key_points__icontains=query)
        )
    if role.isdecimal():
        questions = questions.filter(role=role)
    if level:
        questions = questions.filter(level=level)
    context = {
        "page": Paginator(questions, 6).get_page(request.GET.get("page")),
        "query": query, "role": role, "level": level,
        "roles": Role.objects.all(), "levels": Question.LEVELS,
    }
    return render(request, "interview/question_list.html", context)
''')
    o.replace(V, '''    interviews = request.user.interviews.select_related("role")
    return render(request, "interview/interview_list.html", {"interviews": interviews})
''', '''    interviews = request.user.interviews.select_related("role")
    page = Paginator(interviews, 10).get_page(request.GET.get("page"))
    return render(request, "interview/interview_list.html", {"page": page})
''')
    L, H = T + "question_list.html", T + "interview_list.html"
    o.replace(L, '''<div class="row g-3">
  {% for question in questions %}''', '''<form class="row g-2 mb-3" method="get">
  <div class="col-md-5">
    <input class="form-control" type="search" name="q" value="{{ query }}"
           placeholder="Search questions" aria-label="Search questions">
  </div>
  <div class="col-6 col-md-3">
    <select class="form-select" name="role" aria-label="Role">
      <option value="">All roles</option>
      {% for item in roles %}
      <option value="{{ item.pk }}" {% if role == item.pk|stringformat:"s" %}selected{% endif %}>{{ item }}</option>
      {% endfor %}
    </select>
  </div>
  <div class="col-6 col-md-2">
    <select class="form-select" name="level" aria-label="Level">
      <option value="">All levels</option>
      {% for value, label in levels %}
      <option value="{{ value }}" {% if level == value %}selected{% endif %}>{{ label }}</option>
      {% endfor %}
    </select>
  </div>
  <div class="col-md-2"><button class="btn btn-brand w-100" type="submit">Search</button></div>
</form>

<div class="row g-3">
  {% for question in page %}''')
    o.replace(L, '''  {% endfor %}
</div>
{% endblock %}''', '''  {% endfor %}
</div>
{% include "interview/_pagination.html" %}
{% endblock %}''')
    o.replace(H, "in interviews %}", "in page %}")
    o.replace(H, '''  </table>
</div>
''', '''  </table>
</div>
{% include "interview/_pagination.html" %}
''')


LESSON = K.lesson(kit.L16,
    goal="Help users find the right questions quickly by word, role and level.",
    outcomes=["Search in two fields", "Filter by role and level", "Split a long list into pages"],
    code=[(V, "query = request.GET", 10, "Search and filter", ["`|` between `Q` objects means OR.", "`isdecimal` ignores a wrong role number in the address.", "Filters can be combined, because each one narrows the list."]),
          (V, '"page": Paginator', 3, "Send one page to the template", ["6 questions are shown on each page.", "`get_page` also handles wrong page numbers safely."]),
          kit.S_PAGES],
    open="http://127.0.0.1:8000/questions/?q=python",
    build=["Read `q`, `role` and `level` from `request.GET`.", "Filter with `Q` objects.", "Use `Paginator` with 6 questions per page.", "Create `_pagination.html`.", "Add the search form to the list page."],
    expected=["Searching `django` shows only matching questions", "`/questions/` shows 6 questions and page numbers below them", "The filters stay when you change the page"],
    task=["Add a search box to the questions page.", "Add dropdowns for role and level.", "Show 6 questions on each page.", "Add pages to the history too."],
    done=["?q=sql shows only questions about SQL", "Search, filters and page number work together"],
    extra="Add a dropdown to sort questions by newest or by level.")
