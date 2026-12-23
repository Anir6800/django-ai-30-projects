from kit import Kit, HOST
from text import K

def code(o):
    V = K.V
    o.replace(V, "from django.shortcuts", "from django.core.paginator import Paginator\nfrom django.db.models import Q\nfrom django.http import JsonResponse\nfrom django.shortcuts")
    o.replace(V, '''    skills = Skill.objects.visible_to(request.user)
    return render(request, "exchange/skill_list.html", {"skills": skills})
''', '''    skills = Skill.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    if query:
        skills = skills.filter(Q(name__icontains=query) | Q(description__icontains=query))
    if category:
        skills = skills.filter(category=category)
    page = Paginator(skills, 6).get_page(request.GET.get("page"))
    context = {"page": page, "query": query, "category": category,
               "categories": Skill.CATEGORIES}
    return render(request, "exchange/skill_list.html", context)
''')
    o.replace(V, '''    return render(request, "exchange/request_list.html", {"requests": requests_of(request.user)})
''', '''    requests = requests_of(request.user)
    status = request.GET.get("status", "")
    if status:
        requests = requests.filter(status=status)
    page = Paginator(requests, 10).get_page(request.GET.get("page"))
    context = {"page": page, "status": status, "statuses": ExchangeRequest.STATUSES}
    return render(request, "exchange/request_list.html", context)
''')
    o.replace(V, "from .models import Profile, Skill\n", "from .models import ExchangeRequest, Profile, Skill\n")
    o.append(V, '''

@login_required
def new_messages(request, pk):
    """The chat page asks this address for messages that are newer than ?after=ID."""
    exchange = get_object_or_404(requests_of(request.user), pk=pk)
    after = request.GET.get("after", "0")
    after = int(after) if after.isdecimal() and len(after) < 12 else 0
    found = exchange.messages.filter(pk__gt=after).select_related("author")
    data = [
        {"id": m.pk, "author": m.author.name, "text": m.text,
         "mine": m.author.user_id == request.user.pk}
        for m in found
    ]
    return JsonResponse({"messages": data, "status": exchange.status})
''')
    K.url(o, "request_status", '''
    path("requests/<int:pk>/messages/", views.new_messages, name="new_messages"),
''')
    o.write("exchange/static/exchange/chat.js", '''
// Asks the server every 4 seconds: are there new messages?
const chat = document.getElementById("chat");
let last = Number(chat.dataset.last);

function addBubble(message) {
  const bubble = document.createElement("div");
  bubble.className = message.mine ? "bubble mine" : "bubble";
  const name = document.createElement("small");
  name.textContent = `${message.author}, just now`;
  const text = document.createElement("div");
  text.className = "chat-text";
  text.textContent = message.text; // textContent never runs HTML from a message
  bubble.append(name, text);
  chat.append(bubble);
}

async function checkMessages() {
  const response = await fetch(`${chat.dataset.url}?after=${last}`);
  if (!response.ok) return;
  const data = await response.json();
  for (const message of data.messages) {
    if (message.id <= last) continue;
    addBubble(message);
    last = message.id;
    chat.scrollTop = chat.scrollHeight;
  }
  if (data.status !== chat.dataset.status) location.reload();
}

chat.scrollTop = chat.scrollHeight;
setInterval(() => checkMessages().catch(() => {}), 4000);
''')
    D = K.T + "request_detail.html"
    o.replace(D, '''{% extends "exchange/base.html" %}
''', '''{% extends "exchange/base.html" %}
{% load static %}
''')
    o.replace(D, '''<div id="chat" class="chat">''', '''{% with last=chat|last %}
<div id="chat" class="chat" data-url="{% url 'new_messages' exchange.pk %}"
     data-last="{{ last.pk|default:0|stringformat:"d" }}" data-status="{{ exchange.status }}">
{% endwith %}''')
    o.replace(D, '''Nobody can send new messages here.</p>
{% endif %}
{% endblock %}
''', '''Nobody can send new messages here.</p>
{% endif %}
{% endblock %}

{% block scripts %}
<script src="{% static 'exchange/chat.js' %}"></script>
{% endblock %}
''')
    o.replace(V, '''"chat": exchange.messages.select_related("author")}''', '''"chat": list(exchange.messages.select_related("author"))}''')
    K.pagination(o)
    L, R = K.T + "skill_list.html", K.T + "request_list.html"
    o.replace(L, '''<div class="row g-3">
  {% for skill in skills %}''', '''<form class="row g-2 mb-3" method="get">
  <div class="col-md-6"><input class="form-control" type="search" name="q" value="{{ query }}"
       placeholder="Search a skill" aria-label="Search skills"></div>
  <div class="col-8 col-md-4"><select class="form-select" name="category" aria-label="Category">
    <option value="">All categories</option>
    {% for key, label in categories %}
    <option value="{{ key }}" {% if key == category %}selected{% endif %}>{{ label }}</option>
    {% endfor %}
  </select></div>
  <div class="col-4 col-md-2"><button class="btn btn-brand w-100" type="submit">Search</button></div>
</form>

<div class="row g-3">
  {% for skill in page %}''')
    o.replace(L, '''  {% endfor %}
</div>
{% endblock %}''', '''  {% endfor %}
</div>
{% include "exchange/_pagination.html" %}
{% endblock %}''')
    o.replace(R, '''<div class="table-responsive">''', '''<form class="d-flex gap-2 mb-3" method="get">
  <select class="form-select w-auto" name="status" aria-label="Status filter">
    <option value="">All requests</option>
    {% for key, label in statuses %}
    <option value="{{ key }}" {% if key == status %}selected{% endif %}>{{ label }}</option>
    {% endfor %}
  </select>
  <button class="btn btn-brand" type="submit">Filter</button>
</form>
<div class="table-responsive">''')
    o.replace(R, "in requests %}", "in page %}")
    o.replace(R, "No requests yet.", "No requests found.")
    o.replace(R, '''  </table>
</div>
''', '''  </table>
</div>
{% include "exchange/_pagination.html" %}
''')

LESSON = K.L16(
    title="Search, pages and live chat",
    goal="Find skills quickly, split long lists into pages, and show new chat messages without a refresh.",
    outcomes=["Search and filter a list", "Split a long list into pages", "Update a chat with polling"],
    analogy="Polling is like a child on a long bus ride who asks every few minutes: are we there yet? The page asks the server every 4 seconds: any new messages?",
    concepts=[("Query string", "The part of an address after `?`, such as `?q=chess&page=2`."),
              ("Paginator", "Django's tool that cuts a long list into pages."),
              ("Polling", "The page asks the server again and again at a fixed time.")],
    code=[(K.V, 'query = request.GET', 7, "Search and pages", ["`|` between `Q` objects means OR.", "`get_page` also handles wrong page numbers safely."]),
          (K.V, "found = exchange.messages", 7, "Send only new messages", ["`pk__gt=after` means newer than the last one.", "The answer is JSON, not a full page."]),
          ("exchange/static/exchange/chat.js", "async function checkMessages", 12, "Ask again and again", ["`fetch` asks without reloading the page.", "`setInterval` repeats this every 4 seconds."])],
    open=f"{HOST}/requests/",
    build=["Read `q` and `category` in `skill_list` and use `Paginator`.", "Create `_pagination.html`.", "Write the `new_messages` view that returns JSON.", "Write `chat.js` and load it on the chat page.", "Open the chat in two browsers and test it."],
    expected=["Searching `basics` shows only matching skills", "`/skills/` shows 6 skills and page numbers below them", "A new chat message appears in about 4 seconds without a refresh"],
    mistakes=[("Search is lost on page 2", "Use `{% querystring page=number %}` for the links."),
              ("The same message appears again and again", "Save the newest id in `last` after each message."),
              ("HTML in a message is shown as a real button", "Use `textContent`, never `innerHTML`, for user text.")],
    task=["Add a search box and a category filter to the skills page.", "Show 6 skills on each page.", "Create an address that returns new messages as JSON.", "Update the chat every 4 seconds with JavaScript."],
    done=["Search and page number work together", "Two browsers can chat without a refresh"],
    extra="Learn about WebSockets and Django Channels, which send new messages at once. They need more server setup than polling.",
    quiz=[("What is polling?", "Asking the server again and again at a fixed time."),
          ("Why do we send ?after=ID?", "To get only new messages and keep the answer small."),
          ("Why use textContent and not innerHTML?", "So a message can never run code in the reader's browser.")])
