import kit
from kit import T, V
from text import K


def code(o):
    o = K.ops(o)
    kit.pagination(o)
    o.replace(V, "import Lecture, NoteSet\n", "import Lecture, NoteSet, Subject\n")
    o.replace(V, '''    lectures = Lecture.objects.visible_to(request.user)
    return render(request, "lectures/lecture_list.html", {"lectures": lectures})
''', '''    lectures = Lecture.objects.visible_to(request.user).select_related("subject")
    query = request.GET.get("q", "").strip()
    subject = request.GET.get("subject", "")
    if query:
        lectures = lectures.filter(Q(title__icontains=query) | Q(transcript__icontains=query))
    if subject.isdecimal():
        lectures = lectures.filter(subject=subject)
    context = {
        "page": Paginator(lectures, 4).get_page(request.GET.get("page")),
        "query": query, "subject": subject, "subjects": Subject.objects.all(),
    }
    return render(request, "lectures/lecture_list.html", context)
''')
    o.replace(V, '''    return render(request, "lectures/notes_list.html", {"notes": notes})
''', '''    query = request.GET.get("q", "").strip()
    if query:
        notes = notes.filter(lecture__title__icontains=query)
    page = Paginator(notes, 10).get_page(request.GET.get("page"))
    return render(request, "lectures/notes_list.html", {"page": page, "query": query})
''')
    L, H = T + "lecture_list.html", T + "notes_list.html"
    o.replace(L, '''<div class="row g-3">
  {% for lecture in lectures %}''', '''<form class="row g-2 mb-3" method="get">
  <div class="col-md-6">
    <input class="form-control" type="search" name="q" value="{{ query }}"
           placeholder="Search in titles and text" aria-label="Search lectures">
  </div>
  <div class="col-8 col-md-4">
    <select class="form-select" name="subject" aria-label="Subject">
      <option value="">All subjects</option>
      {% for item in subjects %}
      <option value="{{ item.pk }}" {% if subject == item.pk|stringformat:"s" %}selected{% endif %}>{{ item }}</option>
      {% endfor %}
    </select>
  </div>
  <div class="col-4 col-md-2"><button class="btn btn-brand w-100" type="submit">Search</button></div>
</form>

<div class="row g-3">
  {% for lecture in page %}''')
    o.replace(L, '''  {% endfor %}
</div>
{% endblock %}''', '''  {% endfor %}
</div>
{% include "lectures/_pagination.html" %}
{% endblock %}''')
    o.replace(H, '''<div class="table-responsive">''', '''<form class="input-group mb-3" method="get">
  <input class="form-control" type="search" name="q" value="{{ query }}"
         placeholder="Search by lecture title" aria-label="Search notes">
  <button class="btn btn-brand" type="submit">Search</button>
</form>
<div class="table-responsive">''')
    o.replace(H, "in notes %}", "in page %}")
    o.replace(H, '''  </table>
</div>
''', '''  </table>
</div>
{% include "lectures/_pagination.html" %}
''')


LESSON = K.lesson(kit.L16,
    goal="Help users find a lecture by any word in it, even when there are hundreds.",
    outcomes=["Search in the title and the text", "Filter by subject", "Split a long list into pages"],
    code=[(V, "query = request.GET", 6, "Search and filter", ["`|` between `Q` objects means OR.", "`isdecimal` ignores a wrong subject number in the address."]),
          (V, '"page": Paginator', 2, "Send one page to the template", ["4 lectures are shown on each page.", "`get_page` also handles wrong page numbers safely."]),
          kit.S_PAGES],
    open="http://127.0.0.1:8000/lectures/?q=water",
    build=["Read `q` and `subject` from `request.GET`.", "Filter with `Q` objects.", "Use `Paginator` with 4 lectures per page.", "Create `_pagination.html`.", "Add a search box to My notes too."],
    expected=["Searching `water` shows only lectures that contain it", "`/lectures/` shows 4 lectures and page numbers below them", "The filters stay when you change the page"],
    task=["Add a search box to the lectures page.", "Add a dropdown for the subject.", "Show 4 lectures on each page.", "Add search and pages to My notes."],
    done=["?q=inertia shows only the lecture about Newton's laws", "Search, subject and page number work together"],
    extra="Add a dropdown to sort lectures by newest or by title.")
