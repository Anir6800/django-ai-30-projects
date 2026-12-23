import kit
from text import k

def code(o):
    o = k.ops(o)
    M, V = "donors/models.py", "donors/views.py"
    o.replace(M, '''    needed_by = models.DateField()
''', '''    needed_by = models.DateField()
    message = models.TextField(blank=True)
    message_source = models.CharField(max_length=10, blank=True)
''')
    o.append(M, '''

class ContactRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Waiting for an answer"
        ACCEPTED = "accepted", "Accepted"
        DECLINED = "declined", "Declined"

    need = models.ForeignKey(Need, on_delete=models.CASCADE, related_name="requests")
    donor = models.ForeignKey(Donor, on_delete=models.CASCADE, related_name="requests")
    message = models.TextField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["need", "donor"], name="ask_a_donor_only_once"),
        ]

    def __str__(self):
        return f"Request to {self.donor}"

    @property
    def phone(self):
        """The number is visible only after the donor says yes."""
        return self.donor.phone if self.status == self.Status.ACCEPTED else ""
''')
    o.migration("contact_request")
    o.write("donors/services/contact.py", '''
"""Asking a donor for help."""
from donors.models import ContactRequest, Donor

from .ai import demo_message
from .matching import find_donors


def matches_for(need):
    """Donors this need may contact. The owner's own profile is left out."""
    donors = Donor.objects.visible_to(need.owner).filter(available=True)
    return find_donors(need, donors.exclude(owner=need.owner).select_related("area"))


def ask_donor(need, donor):
    """Returns the request. Asking twice does not create a second one."""
    status = ContactRequest.Status.PENDING
    if donor.owner is None:
        # Sample donors have no account, so they say yes at once for practice.
        status = ContactRequest.Status.ACCEPTED
    request, _ = ContactRequest.objects.get_or_create(need=need, donor=donor, defaults={
        "message": need.message or demo_message(need), "status": status,
    })
    return request
''')
    o.replace(V, "import Area, Donor, Need\n", "import Area, ContactRequest, Donor, Need\n")
    o.replace(V, "from .services.matching import find_donors, match_map\n", "from .services.contact import ask_donor, matches_for\nfrom .services.matching import match_map\n")
    o.replace(V, '''    donors = Donor.objects.visible_to(request.user).filter(available=True)
    donors = donors.exclude(owner=request.user).select_related("area")
    matches = find_donors(need, donors)
    context = {"need": need, "matches": matches, "map_data": match_map(need, matches)}
    if request.method == "POST":
        context["message"], context["message_source"] = get_message(need)
''', '''    if request.method == "POST":
        need.message, need.message_source = get_message(need)
        need.save()
        return redirect("need_detail", pk=need.pk)
    matches = matches_for(need)
    asked = {item.donor_id: item for item in need.requests.select_related("donor")}
    for match in matches:
        match["request"] = asked.get(match["donor"].pk)
    context = {"need": need, "matches": matches, "map_data": match_map(need, matches)}
''')
    o.append(V, '''

@login_required
@require_POST
def request_create(request, pk, donor_pk):
    need = get_object_or_404(Need, pk=pk, owner=request.user)
    for match in matches_for(need):
        if match["donor"].pk == donor_pk:
            ask_donor(need, match["donor"])
            messages.success(request, f"Request sent to {match['donor'].short_name}")
            return redirect("need_detail", pk=need.pk)
    raise Http404("This donor does not match the need")


@login_required
def request_list(request):
    sent = ContactRequest.objects.filter(need__owner=request.user)
    received = ContactRequest.objects.filter(donor__owner=request.user)
    return render(request, "donors/request_list.html", {
        "sent": sent.select_related("need", "donor"),
        "received": received.select_related("need", "donor"),
    })


@login_required
@require_POST
def request_answer(request, pk):
    waiting = ContactRequest.objects.filter(status="pending", donor__owner=request.user)
    item = get_object_or_404(waiting, pk=pk)
    accepted = request.POST.get("answer") == "yes"
    item.status = "accepted" if accepted else "declined"
    item.save()
    messages.success(request, "Your answer was saved.")
    return redirect("request_list")
''')
    o.replace(V, "from django.shortcuts", "from django.http import Http404\nfrom django.shortcuts")
    o.replace(V, "from django.utils import timezone\n", "from django.utils import timezone\nfrom django.views.decorators.http import require_POST\n")
    o.replace("donors/urls.py", '''name="need_delete"),
''', '''name="need_delete"),
    path("needs/<int:pk>/ask/<int:donor_pk>/", views.request_create, name="request_create"),
    path("requests/", views.request_list, name="request_list"),
    path("requests/<int:pk>/answer/", views.request_answer, name="request_answer"),
''')
    D = "@T@need_detail.html"
    o.replace(D, "{% if message %}<span", "{% if need.message %}<span")
    o.replace(D, "{% if message_source ==", "{% if need.message_source ==")
    o.replace(D, "{% if message %}{{ message|linebreaks }}{% endif %}", '''{% if need.message %}{{ need.message|linebreaks }}
      {% else %}<p class="small">This message goes to the donors you ask.</p>{% endif %}''')
    o.replace("@T@_matches.html", '''    </div>
  </div>
  {% empty %}''', '''    </div>
    {% if match.request %}
      <span class="small text-end">{{ match.request.get_status_display }}<br>
        {% if match.request.phone %}<strong>{{ match.request.phone }}</strong>{% endif %}</span>
    {% else %}
    <form method="post" action="{% url 'request_create' need.pk match.donor.pk %}">
      {% csrf_token %}
      <button class="btn btn-outline-danger btn-sm" type="submit">Ask</button>
    </form>
    {% endif %}
  </div>
  {% empty %}''')
    o.page("request_list", "Requests", '''
<h1 class="h3">Requests</h1>
<h2 class="h5 mt-4">People who asked me</h2>
<div class="list-group">
  {% for item in received %}
  <div class="list-group-item">
    <strong>{{ item.need }}</strong>, by {{ item.need.needed_by|date:"d M Y" }}
    <p class="my-2">{{ item.message }}</p>
    {% if item.status == "pending" %}
    <form method="post" action="{% url 'request_answer' item.pk %}">
      {% csrf_token %}
      <button class="btn btn-success btn-sm" name="answer" value="yes">Yes, share my phone number</button>
      <button class="btn btn-outline-secondary btn-sm" name="answer" value="no">Sorry, not now</button>
    </form>
    {% else %}<span class="badge text-bg-secondary">{{ item.get_status_display }}</span>{% endif %}
  </div>
  {% empty %}<p>Nobody has asked you yet.</p>{% endfor %}
</div>
<h2 class="h5 mt-4">People I asked</h2>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Donor</th><th>Need</th><th>Answer</th><th>Phone</th></tr></thead>
    <tbody>
      {% for item in sent %}
      <tr>
        <td>{{ item.donor }}{% if not item.donor.owner %} <span class="badge text-bg-secondary">Sample</span>{% endif %}</td>
        <td><a href="{% url 'need_detail' item.need.pk %}">{{ item.need }}</a></td>
        <td>{{ item.get_status_display }}</td>
        <td>{{ item.phone|default:"Hidden" }}</td>
      </tr>
      {% empty %}
      <tr><td colspan="4">You have not asked anyone yet.</td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>
<p class="small text-secondary">Sample donors are made up. They say yes at once, so you can practise. Do not call these numbers.</p>''')
    o.menu("Blood needs", "request_list", "Requests")
    o.replace("donors/admin.py", "import Area, Donor, Need\n", "import Area, ContactRequest, Donor, Need\n")
    o.append("donors/admin.py", '''

@admin.register(ContactRequest)
class ContactRequestAdmin(admin.ModelAdmin):
    list_display = ["donor", "need", "status", "created_at"]
    list_filter = ["status"]
''')

LESSON = k.t(dict(
    title="Requests: phone only after a yes",
    goal="Send a request to a donor, let the donor answer, and show the phone number only after a yes.",
    outcomes=["Save a request with a status", "Protect data with one property", "Show sent and received requests"],
    analogy="A good friend does not give your number to a stranger. The friend asks you first, and shares it only when you say yes.",
    concepts=[("Status field", "One word that says where the request is: pending, accepted or declined."),
              ("UniqueConstraint", "A database rule. Here, one need can ask the same donor only once."),
              ("require_POST", "The view answers only a form button, never a plain link.")],
    code=[("donors/models.py", "def phone(self)", 3, "One place for the privacy rule", ["Every page and the API use this property.", "Without a yes it returns an empty text."]),
          ("donors/services/contact.py", "def ask_donor", 10, "Ask a donor", ["Sample donors have no account, so they accept at once.", "A real donor must answer first.", "`get_or_create` avoids double requests."]),
          ("donors/views.py", "def request_answer", 8, "The donor's answer", ["Only the owner of the donor profile can answer.", "An answer can be given only once."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/requests/",
    build=["Create the `ContactRequest` model and migrate.", "Write `services/contact.py`.", "Add an Ask button beside every match.", "Write the views for asking and answering.", "Create the Requests page and add it to the menu.", "Test with two accounts in two different browsers."],
    expected=["Asking a sample donor shows a fake phone number at once", "A real donor sees the request and can say yes or no", "The phone stays hidden while the answer is pending"],
    mistakes=[("`405 Method Not Allowed`", "Use a form with `method=\"post\"`, not a link."),
              ("`UNIQUE constraint failed`", "Use `get_or_create`, so one donor is asked only once."),
              ("The phone is in the page's HTML", "Hiding it with CSS is not enough. Do not send it to the page at all.")],
    task=["Create a ContactRequest model with a status.", "Add an Ask button for each matching donor.", "Let the donor accept or decline.", "Show the phone only after the donor accepts."],
    done=["The phone is hidden while the answer is pending", "Another user cannot answer for the donor"],
    extra="Let the donor cancel an accepted request, so the phone is hidden again.",
    quiz=[("When is the phone number visible?", "Only after the donor accepts the request."),
          ("Why is the rule written in one property?", "One place for the rule means no page can forget it."),
          ("Why do sample donors accept at once?", "They have no account, and students can see the full flow.")]))
