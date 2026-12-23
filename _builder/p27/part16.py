import kit
from kit import T, V
from text import K


def code(o):
    o = K.ops(o)
    kit.pagination(o)
    o.replace(V, "import Attempt, Phrase\n", "import Attempt, Language, Phrase\n")
    o.replace(V, '''    phrases = Phrase.objects.visible_to(request.user)
    return render(request, "speaking/phrase_list.html", {"phrases": phrases})
''', '''    phrases = Phrase.objects.visible_to(request.user).select_related("language")
    query = request.GET.get("q", "").strip()
    language, level = request.GET.get("language", ""), request.GET.get("level", "")
    if query:
        phrases = phrases.filter(Q(text__icontains=query) | Q(meaning__icontains=query))
    if language.isdecimal():
        phrases = phrases.filter(language=language)
    if level:
        phrases = phrases.filter(level=level)
    context = {
        "page": Paginator(phrases, 6).get_page(request.GET.get("page")),
        "query": query, "language": language, "level": level,
        "languages": Language.objects.all(), "levels": Phrase.LEVELS,
    }
    return render(request, "speaking/phrase_list.html", context)
''')
    o.replace(V, '''    return render(request, "speaking/attempt_list.html", {"attempts": attempts})
''', '''    result = request.GET.get("result", "")
    if result == "practise":
        attempts = attempts.filter(score__lt=80)
    elif result == "good":
        attempts = attempts.filter(score__gte=80)
    page = Paginator(attempts, 10).get_page(request.GET.get("page"))
    return render(request, "speaking/attempt_list.html", {"page": page, "result": result})
''')
    L, H = T + "phrase_list.html", T + "attempt_list.html"
    o.replace(L, '''<div class="row g-3">
  {% for phrase in phrases %}''', '''<form class="row g-2 mb-3" method="get">
  <div class="col-md-5">
    <input class="form-control" type="search" name="q" value="{{ query }}"
           placeholder="Search in phrases and meanings" aria-label="Search phrases">
  </div>
  <div class="col-6 col-md-3">
    <select class="form-select" name="language" aria-label="Language">
      <option value="">All languages</option>
      {% for item in languages %}
      <option value="{{ item.pk }}" {% if language == item.pk|stringformat:"s" %}selected{% endif %}>{{ item }}</option>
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
  {% for phrase in page %}''')
    o.replace(L, '''  {% endfor %}
</div>
{% endblock %}''', '''  {% endfor %}
</div>
{% include "speaking/_pagination.html" %}
{% endblock %}''')
    o.replace(H, '''<div class="table-responsive">''', '''<form class="d-flex gap-2 mb-3" method="get">
  <select class="form-select w-auto" name="result" aria-label="Result filter">
    <option value="">All results</option>
    <option value="practise" {% if result == "practise" %}selected{% endif %}>Below 80%</option>
    <option value="good" {% if result == "good" %}selected{% endif %}>80% and above</option>
  </select>
  <button class="btn btn-brand" type="submit">Filter</button>
</form>
<div class="table-responsive">''')
    o.replace(H, "in attempts %}", "in page %}")
    o.replace(H, '''  </table>
</div>
''', '''  </table>
</div>
{% include "speaking/_pagination.html" %}
''')


LESSON = K.lesson(kit.L16,
    goal="Help users find phrases by word, language and level, and find the results they should repeat.",
    outcomes=["Search in two fields", "Filter by language, level and score", "Split a long list into pages"],
    code=[(V, "query = request.GET", 8, "Search and filter", ["`|` between `Q` objects means OR.", "`isdecimal` ignores a wrong language number in the address.", "Filters can be combined, because each one narrows the list."]),
          (V, 'result = request.GET', 5, "Filter by score", ["`__lt` means less than.", "`__gte` means greater than or equal to."]),
          kit.S_PAGES],
    open="http://127.0.0.1:8000/phrases/?q=how",
    build=["Read `q`, `language` and `level` from `request.GET`.", "Filter with `Q` objects.", "Use `Paginator` with 6 phrases per page.", "Create `_pagination.html`.", "Add a score filter to the history page."],
    expected=["Searching `water` finds the Hindi phrase by its meaning", "`/phrases/` shows 6 phrases and page numbers below them", "The filters stay when you change the page"],
    task=["Add a search box to the phrases page.", "Add dropdowns for language and level.", "Show 6 phrases on each page.", "Add a score filter to the history page."],
    done=["?q=library shows the Spanish phrase", "Search, filters and page number work together"],
    extra="Add a dropdown to sort phrases by newest or by level.")
