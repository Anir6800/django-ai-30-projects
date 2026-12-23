from kit import Kit, HOST
from text import K

def code(o):
    V = K.V
    o.replace(V, "from django.shortcuts", "from django.core.paginator import Paginator\nfrom django.db.models import Q\nfrom django.shortcuts")
    o.replace(V, '''    ideas = ProjectIdea.objects.visible_to(request.user)
    return render(request, "teams/idea_list.html", {"ideas": ideas})
''', '''    ideas = ProjectIdea.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    topic = request.GET.get("topic", "")
    if query:
        ideas = ideas.filter(
            Q(title__icontains=query)
            | Q(summary__icontains=query)
            | Q(skills__name__icontains=query)
        ).distinct()
    if topic:
        ideas = ideas.filter(topic=topic)
    page = Paginator(ideas, 4).get_page(request.GET.get("page"))
    context = {"page": page, "query": query, "topic": topic, "topics": ProjectIdea.TOPICS}
    return render(request, "teams/idea_list.html", context)
''')
    o.replace(V, '''    invites = Invite.objects.select_related("idea", "person")
''', '''    invites = Invite.objects.select_related("idea", "person")
    status = request.GET.get("status", "")
    if status:
        invites = invites.filter(status=status)
''')
    o.replace(V, '''        "sent": invites.filter(idea__owner=request.user),
''', '''        "page": Paginator(invites.filter(idea__owner=request.user), 10).get_page(
            request.GET.get("page")),
        "status": status, "statuses": Invite.STATUSES,
''')
    K.pagination(o)
    L, I = K.T + "idea_list.html", K.T + "invite_list.html"
    o.replace(L, '''<div class="row g-3">
  {% for idea in ideas %}''', '''<form class="row g-2 mb-3" method="get">
  <div class="col-md-6"><input class="form-control" type="search" name="q" value="{{ query }}"
       placeholder="Search by title, text or skill" aria-label="Search ideas"></div>
  <div class="col-8 col-md-4"><select class="form-select" name="topic" aria-label="Topic">
    <option value="">All topics</option>
    {% for key, label in topics %}
    <option value="{{ key }}" {% if key == topic %}selected{% endif %}>{{ label }}</option>
    {% endfor %}
  </select></div>
  <div class="col-4 col-md-2"><button class="btn btn-brand w-100" type="submit">Search</button></div>
</form>

<div class="row g-3">
  {% for idea in page %}''')
    o.replace(L, '''  {% endfor %}
</div>
{% endblock %}''', '''  {% endfor %}
</div>
{% include "teams/_pagination.html" %}
{% endblock %}''')
    o.replace(I, '''<h1 class="h3">Invites</h1>
''', '''<h1 class="h3">Invites</h1>
<form class="d-flex gap-2" method="get">
  <select class="form-select w-auto" name="status" aria-label="Answer filter">
    <option value="">All answers</option>
    {% for key, label in statuses %}
    <option value="{{ key }}" {% if key == status %}selected{% endif %}>{{ label }}</option>
    {% endfor %}
  </select>
  <button class="btn btn-brand" type="submit">Filter</button>
</form>
''')
    o.replace(I, "in sent %}", "in page %}")
    o.replace(I, "No invites yet.", "No invites found.")
    o.replace(I, '''  </table>
</div>
''', '''  </table>
</div>
{% include "teams/_pagination.html" %}
''')

LESSON = K.L16(
    goal="Help students find ideas and invites quickly, even when there are hundreds.",
    code=[(K.V, 'query = request.GET', 11, "Search and filter", ["`|` between `Q` objects means OR.", "`skills__name` searches in the connected skills.", "`distinct()` removes repeated rows."]),
          (K.V, 'status = request.GET', 3, "Filter invites", ["An empty value shows all invites.", "The same rule works for received and sent invites."]),
          K.x(Kit.PAGE_NOTE)],
    open=f"{HOST}/ideas/?q=design",
    build=["Read `q` and `topic` from `request.GET` in `idea_list`.", "Filter with `Q` objects.", "Use `Paginator` with 4 ideas per page.", "Create `_pagination.html`.", "Add an answer filter to the invites page."],
    expected=["Searching `design` shows only ideas that need a design skill", "`/ideas/` shows 4 ideas and page numbers below them", "The search word stays when you change the page"],
    mistakes=[("The same idea appears three times", "Add `.distinct()` after searching in connected skills."),
              ("Search is lost on page 2", "Use `{% querystring page=number %}` for the links."),
              ("The list is empty after the change", "Loop over `page`, not `ideas`.")],
    task=["Add a search box to the ideas page.", "Search in title, summary and skills.", "Add a topic filter and show 4 ideas on each page.", "Add an answer filter to the invites page."],
    done=["?q=react shows only ideas that need React", "Search and page number work together"],
    extra="Add a dropdown to sort ideas by newest or by title.")
