from kit import RUN, HOST
from text import K

def code(o):
    o.append(K.M, '''

class ExchangeRequest(models.Model):
    STATUSES = [("pending", "Waiting"), ("accepted", "Accepted"),
                ("declined", "Declined"), ("closed", "Closed")]

    sender = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="sent")
    receiver = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="received")
    sender_teaches = models.JSONField(default=list)
    receiver_teaches = models.JSONField(default=list)
    score = models.PositiveSmallIntegerField()
    status = models.CharField(max_length=10, choices=STATUSES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.sender} and {self.receiver}"


class Message(models.Model):
    exchange = models.ForeignKey(
        ExchangeRequest, on_delete=models.CASCADE, related_name="messages")
    author = models.ForeignKey(Profile, on_delete=models.CASCADE)
    text = models.TextField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"Message {self.pk} from {self.author}"
''')
    o.run("manage.py", "makemigrations", "exchange", "-n", "request_message")
    o.write(K.S + "requests.py", '''
"""Rules for requests and chat. The web pages and the API both use this file."""
from django.db.models import Q

from exchange.models import ExchangeRequest, Message

from .matcher import score_person


class RequestError(Exception):
    """A problem we can explain to the user."""


def requests_of(user):
    mine = Q(sender__user=user) | Q(receiver__user=user)
    return ExchangeRequest.objects.filter(mine).select_related("sender", "receiver")


def send_request(me, person, text):
    pair = Q(sender=me, receiver=person) | Q(sender=person, receiver=me)
    if ExchangeRequest.objects.filter(pair).exists():
        raise RequestError("There is already a request between you two.")
    match = score_person(me, person)
    if not match["i_teach"] and not match["they_teach"]:
        raise RequestError("You have no skills to swap with this student.")
    exchange = ExchangeRequest.objects.create(
        sender=me, receiver=person, score=match["score"],
        sender_teaches=match["i_teach"], receiver_teaches=match["they_teach"],
    )
    Message.objects.create(exchange=exchange, author=me, text=text)
    return exchange


def change_status(exchange, user, action):
    """Only the receiver answers. Both sides can close an accepted exchange."""
    if exchange.status == "pending" and exchange.receiver.user == user:
        new = {"accept": "accepted", "decline": "declined"}.get(action)
    elif exchange.status == "accepted" and action == "close":
        new = "closed"
    else:
        new = None
    if new is None:
        raise RequestError("This action is not possible now.")
    exchange.status = new
    exchange.save(update_fields=["status"])
''')
    o.replace(K.F, "import Profile, Skill\n", "import Message, Profile, Skill\n")
    o.append(K.F, '''

class MessageForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Message
        fields = ["text"]
        labels = {"text": "Message"}
        widgets = {"text": forms.Textarea(attrs={"rows": 3})}
''')
    V = K.V
    o.replace(V, "import ProfileForm, SignUpForm, SkillForm\nfrom .models import Profile, Skill\n", "import MessageForm, ProfileForm, SignUpForm, SkillForm\nfrom .models import Profile, Skill\n")
    o.replace(V, "import find_matches, score_person\n", "import find_matches, score_person\nfrom .services.requests import RequestError, change_status, requests_of, send_request\n")
    o.replace(V, '''    context = {"person": person, "match": match}
    if request.method == "POST":
        context["message"], context["source"] = get_message(match)
    return render(request, "exchange/request_form.html", context)
''', '''    form, source = MessageForm(request.POST or None), None
    if request.POST.get("action") == "suggest":
        text, source = get_message(match)
        form = MessageForm(initial={"text": text})
    elif request.method == "POST" and form.is_valid():
        try:
            exchange = send_request(me, person, form.cleaned_data["text"])
            messages.success(request, f"Request sent to {person.name}.")
            return redirect("request_detail", pk=exchange.pk)
        except RequestError as error:
            messages.error(request, str(error))
    context = {"person": person, "match": match, "form": form, "source": source}
    return render(request, "exchange/request_form.html", context)


@login_required
def request_list(request):
    return render(request, "exchange/request_list.html", {"requests": requests_of(request.user)})


@login_required
def request_detail(request, pk):
    exchange = get_object_or_404(requests_of(request.user), pk=pk)
    form = MessageForm(request.POST or None)
    if request.method == "POST" and exchange.status == "accepted" and form.is_valid():
        message = form.save(commit=False)
        message.exchange = exchange
        message.author = request.user.profile
        message.save()
        return redirect("request_detail", pk=exchange.pk)
    context = {"exchange": exchange, "form": form,
               "chat": exchange.messages.select_related("author")}
    return render(request, "exchange/request_detail.html", context)


@login_required
def request_status(request, pk):
    exchange = get_object_or_404(requests_of(request.user), pk=pk)
    if request.method == "POST":
        try:
            change_status(exchange, request.user, request.POST.get("action"))
            messages.success(request, f"Request {exchange.get_status_display().lower()}.")
        except RequestError as error:
            messages.error(request, str(error))
    return redirect("request_detail", pk=exchange.pk)
''')
    K.url(o, "request_create", '''
    path("requests/", views.request_list, name="request_list"),
    path("requests/<int:pk>/", views.request_detail, name="request_detail"),
    path("requests/<int:pk>/status/", views.request_status, name="request_status"),
''')
    I = K.T + "request_form.html"
    text = (o.root / I).read_text(); s, e = text.index("    <form method"), text.index("  </div>\n</div>\n{% endblock")
    o.replace(I, text[s:e], '''    <form method="post" class="card card-body">
      {% csrf_token %}
      {% if source %}<p class="mb-2">Suggested message {% include "exchange/_source.html" %}</p>{% endif %}
      {% include "exchange/_fields.html" %}
      <div class="d-flex flex-wrap gap-2">
        <button class="btn btn-outline-secondary" name="action" value="suggest" formnovalidate>Suggest a message</button>
        <button class="btn btn-brand" name="action" value="send">Send request</button>
      </div>
    </form>
    <p class="small text-secondary mt-2">Read the message and change it before you send it.</p>
''')
    K.page(o, "request_list.html", "Requests", '''
<h1 class="h3">Requests and chats</h1>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Date</th><th>Student</th><th>They teach</th><th>You teach</th><th>Status</th><th></th></tr></thead>
    <tbody>
      {% for item in requests %}
      <tr>
        <td>{{ item.created_at|date:"d M Y" }}</td>
        {% if item.sender.user == user %}
        <td>{{ item.receiver.name }}<br><small class="text-secondary">sent by you</small></td>
        <td>{{ item.receiver_teaches|join:", " }}</td><td>{{ item.sender_teaches|join:", " }}</td>
        {% else %}
        <td>{{ item.sender.name }}<br><small class="text-secondary">sent to you</small></td>
        <td>{{ item.sender_teaches|join:", " }}</td><td>{{ item.receiver_teaches|join:", " }}</td>
        {% endif %}
        <td>{% include "exchange/_status.html" %}</td>
        <td><a href="{% url 'request_detail' item.pk %}">Open</a></td>
      </tr>
      {% empty %}
      <tr><td colspan="6">No requests yet. <a href="{% url 'match_list' %}">Find a partner</a></td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>''')
    o.write(K.T + "_status.html", '''
<span class="badge {% if item.status == 'accepted' %}text-bg-success{% elif item.status == 'pending' %}text-bg-warning{% else %}text-bg-secondary{% endif %}">
  {{ item.get_status_display }}
</span>
''')
    K.page(o, "request_detail.html", "Chat", '''
<a href="{% url 'request_list' %}">Back to requests</a>
<div class="d-flex justify-content-between align-items-center mt-3">
  <h1 class="h3 mb-0">{{ exchange.sender.name }} and {{ exchange.receiver.name }}</h1>
  {% include "exchange/_status.html" with item=exchange %}
</div>
<p class="text-secondary">
  {{ exchange.sender.name }} teaches: {{ exchange.sender_teaches|join:", "|default:"nothing yet" }} |
  {{ exchange.receiver.name }} teaches: {{ exchange.receiver_teaches|join:", "|default:"nothing yet" }}
</p>

<div id="chat" class="chat">
  {% for message in chat %}
  <div class="bubble {% if message.author.user == user %}mine{% endif %}">
    <small>{{ message.author.name }}, {{ message.created_at|date:"d M, h:i A" }}</small>
    <div class="chat-text">{{ message.text }}</div>
  </div>
  {% endfor %}
</div>

{% if exchange.status == "pending" and exchange.receiver.user == user %}
<form method="post" action="{% url 'request_status' exchange.pk %}" class="d-flex gap-2">
  {% csrf_token %}
  <button class="btn btn-brand" name="action" value="accept">Accept and chat</button>
  <button class="btn btn-outline-secondary" name="action" value="decline">Decline</button>
</form>
{% elif exchange.status == "pending" %}
<p>The chat opens when {{ exchange.receiver.name }} accepts your request.</p>
{% elif exchange.status == "accepted" %}
<form method="post" class="card card-body mb-3">
  {% csrf_token %}
  {% include "exchange/_fields.html" %}
  <button class="btn btn-brand" type="submit">Send</button>
</form>
<form method="post" action="{% url 'request_status' exchange.pk %}">
  {% csrf_token %}
  <button class="btn btn-outline-danger btn-sm" name="action" value="close">Close this exchange</button>
</form>
{% else %}
<p>This chat is closed. Nobody can send new messages here.</p>
{% endif %}''')
    o.append("exchange/static/exchange/style.css", '''
.chat { max-height: 420px; overflow-y: auto; margin-bottom: 1rem; }
.bubble {
  background: white; border: 1px solid #e2e8f0; border-radius: .75rem;
  padding: .5rem .9rem; margin-bottom: .5rem; width: fit-content; max-width: 80%;
}
.bubble.mine { background: var(--soft); margin-left: auto; }
.bubble small { color: #64748b; }
.chat-text { white-space: pre-wrap; overflow-wrap: anywhere; }
''')
    K.nav(o, "Matches", "request_list", "Requests")
    o.replace("exchange/admin.py", "import Profile, Skill", "import ExchangeRequest, Profile, Skill")
    o.append("exchange/admin.py", '''

@admin.register(ExchangeRequest)
class ExchangeRequestAdmin(admin.ModelAdmin):
    """Chat messages are private, so they are not shown in the admin."""
    list_display = ["sender", "receiver", "score", "status", "created_at"]
    list_filter = ["status"]
''')

LESSON = dict(
    title="Save requests and open a chat",
    goal="Save every request, let the other student accept it, and open a private chat for the two.",
    outcomes=["Save a status with choices", "Connect messages to one request", "Allow only the two students to read a chat"],
    analogy="A request is like knocking on a door. The other person can open it or say no. Only after the door is open can you both sit and talk, and both can leave at any time.",
    concepts=[("Status", "A small word that shows the present step: waiting, accepted, declined or closed."),
              ("One to many", "One request has many messages. Each message belongs to one request."),
              ("Service function", "One function with the rules, used by pages and later by the API.")],
    code=[(K.S + "requests.py", "def requests_of", 3, "Only my requests", ["I can be the sender or the receiver.", "Every page and the API start from this function."]),
          (K.S + "requests.py", 'if exchange.status == "pending" and', 8, "Clear rules for every step", ["Only the receiver can accept or decline.", "Both sides can close a chat at any time."]),
          (K.V, "def request_detail", 10, "Read and write messages", ["Other users get a 404.", "New messages are saved only when the request is accepted."])],
    run=RUN, open=f"{HOST}/requests/",
    build=["Create the `ExchangeRequest` and `Message` models and migrate.", "Write `services/requests.py`.", "Add a send button to the request page.", "Write the list, chat and status views.", "Design the chat bubbles in CSS.", "Test with two accounts in two browsers."],
    expected=["A sent request appears in both accounts", "The chat opens only after Accept", "A third account gets Page not found"],
    mistakes=[("Sample students never answer", "They are only sample data. Make a second account to test the chat."),
              ("Another user can read the chat", "Start from `requests_of(request.user)`, not from all requests."),
              ("New messages appear only after a refresh", "This is normal today. Tomorrow we add live updates.")],
    task=["Create a request model with a status and a message model.", "Let the receiver accept or decline.", "Open the chat only after accepting.", "Let both students close the exchange."],
    done=["Two accounts can chat with each other", "A third account cannot open the chat"],
    extra="Show the last message of each chat in the requests list.",
    quiz=[("Who can accept a request?", "Only the student who received it."),
          ("Why can both sides close the chat?", "Everyone must be able to stop contact at any time."),
          ("Why are chats not shown in the admin?", "They are private messages between two students.")])
