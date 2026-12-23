from common import PAGINATION_HTML, lesson

T = "captions/templates/captions/"

def code(o):
    V = "captions/views.py"
    o.replace(V, "from django.http import", "from django.core.paginator import Paginator\nfrom django.db.models import Q\nfrom django.http import")
    o.replace(V, "import Post, Suggestion\n", "import MOODS, Post, Suggestion\n")
    o.replace(V, '''.select_related("topic")
    return render(request, "captions/post_list.html", {"posts": posts})
''', '''.select_related("topic")
    query = request.GET.get("q", "").strip()
    mood = request.GET.get("mood", "")
    if query:
        posts = posts.filter(
            Q(title__icontains=query)
            | Q(caption__icontains=query)
            | Q(hashtags__icontains=query)
            | Q(topic__name__icontains=query)
        )
    if mood:
        posts = posts.filter(mood=mood)
    page = Paginator(posts, 6).get_page(request.GET.get("page"))
    context = {"page": page, "query": query, "mood": mood, "moods": MOODS}
    return render(request, "captions/post_list.html", context)
''')
    o.replace(V, '''.select_related("post")
    return render(request, "captions/suggestion_list.html", {"suggestions": suggestions})
''', '''.select_related("post")
    mood = request.GET.get("mood", "")
    if mood:
        suggestions = suggestions.filter(mood=mood)
    page = Paginator(suggestions, 10).get_page(request.GET.get("page"))
    context = {"page": page, "mood": mood, "moods": MOODS}
    return render(request, "captions/suggestion_list.html", context)
''')
    o.write(T + "_pagination.html", PAGINATION_HTML)
    L, C = T + "post_list.html", T + "suggestion_list.html"
    options = '''{% for key, label in moods %}<option value="{{ key }}" {% if key == mood %}selected{% endif %}>{{ label }}</option>{% endfor %}'''
    o.replace(L, '''<div class="row g-3">
  {% for post in posts %}''', f'''<form class="row g-2 mb-3" method="get">
  <div class="col-md-7"><input class="form-control" type="search" name="q" value="{{{{ query }}}}"
       placeholder="Search by title, caption, hashtag or topic" aria-label="Search posts"></div>
  <div class="col-md-3">
    <select class="form-select" name="mood" aria-label="Mood">
      <option value="">All moods</option>
      {options}
    </select>
  </div>
  <div class="col-md-2 d-grid"><button class="btn btn-brand" type="submit">Search</button></div>
</form>

<div class="row g-3">
  {{% for post in page %}}''')
    o.replace(L, '''  {% endfor %}
</div>
{% endblock %}''', '''  {% endfor %}
</div>
{% include "captions/_pagination.html" %}
{% endblock %}''')
    o.replace(C, '''<div class="table-responsive">''', f'''<form class="d-flex gap-2 mb-3" method="get">
  <select class="form-select w-auto" name="mood" aria-label="Mood filter">
    <option value="">All moods</option>
    {options}
  </select>
  <button class="btn btn-brand" type="submit">Filter</button>
</form>
<div class="table-responsive">''')
    o.replace(C, "in suggestions %}", "in page %}")
    o.replace(C, "No suggestions yet.", "No suggestions found.")
    o.replace(C, '''  </table>
</div>
''', '''  </table>
</div>
{% include "captions/_pagination.html" %}
''')

LESSON = lesson(
    title="Search, filters and pagination",
    goal="Help users find a post quickly, even when there are hundreds.",
    outcomes=["Search in several fields", "Filter by mood", "Split a long list into pages"],
    analogy="A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.",
    concepts=[("Query string", "The part of an address after `?`, such as `?q=food&mood=proud`."),
              ("icontains", "Finds text anywhere and ignores capital letters."),
              ("Paginator", "Django's tool that cuts a long list into pages.")],
    code=[("captions/views.py", "    if query:\n"[:13], 9, "Search and filter", ["`|` between `Q` objects means OR.", "`topic__name` looks inside the linked Topic table.", "Both filters work together."]),
          ("captions/views.py", "page = Paginator(posts", 3, "Six posts on each page", ["`get_page` also handles wrong page numbers safely.", "The chosen values go back to the page, so the form remembers them."]),
          ("captions/templates/captions/_pagination.html", "{% for number", 5, "Page links", ["`{% querystring %}` changes only the page number.", "The search word stays in the address."])],
    open="http://127.0.0.1:8000/posts/?q=food",
    build=["Read `q` and `mood` from `request.GET` in `post_list`.", "Filter with `Q` objects.", "Use `Paginator` with 6 posts per page.", "Create `_pagination.html`.", "Add a mood filter to the history page."],
    expected=["Searching `biryani` shows only the lunch post", "`/posts/` shows 6 posts and page numbers below them", "The search word stays when you change the page"],
    mistakes=[("Search is lost on page 2", "Use `{% querystring page=number %}` for the links."),
              ("`Invalid block tag 'querystring'`", "You need Django 5.1 or newer."),
              ("The list is empty after the change", "Loop over `page`, not `posts`.")],
    task=["Add a search box to the posts page.", "Search in title, caption, hashtags and topic.", "Show 6 posts on each page.", "Add a mood filter to both pages."],
    done=["?q=beach shows only the beach post", "Search, filter and page number work together"],
    extra="Make every hashtag a link that searches for that hashtag.",
    quiz=[("Which method is used for a search form, GET or POST?", "GET, because it only reads data and the link can be shared."),
          ("What does topic__name__icontains do?", "It searches in the name of the linked topic."),
          ("What does get_page do with page=9999?", "It returns the last page and does not crash.")])
