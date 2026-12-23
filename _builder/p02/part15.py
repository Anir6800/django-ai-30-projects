from common import lesson, nav
from text import P

T = "lostfound/templates/lostfound/"

def code(o):
    M, V, F = "lostfound/models.py", "lostfound/views.py", "lostfound/forms.py"
    o.replace(M, "from django.db import models\n", "from django.db import models\nfrom django.db.models import Q\n")
    o.replace(M, '''        return self.owner_id is not None and self.owner_id == user.id
''', '''        """The owner, and people whose claim was accepted."""
        if self.owner_id is None or not user.is_authenticated:
            return False
        accepted = self.claims.filter(claimant=user, status="accepted")
        return self.owner == user or accepted.exists()
''')
    o.replace(M, '''    photo_hash = models.CharField(max_length=16, blank=True, editable=False)
''', '''    photo_hash = models.CharField(max_length=16, blank=True, editable=False)
    returned = models.BooleanField(default=False, editable=False)
''')
    o.append(M, '''

class ClaimQuerySet(models.QuerySet):
    def for_user(self, user):
        """Claims the user sent, and claims on the user's items."""
        return self.filter(Q(claimant=user) | Q(item__owner=user))


class Claim(models.Model):
    STATUSES = [("pending", "Waiting"), ("accepted", "Accepted"), ("rejected", "Rejected")]

    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="claims")
    claimant = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="claims"
    )
    message = models.TextField(max_length=500)
    score = models.PositiveSmallIntegerField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUSES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = ClaimQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["item", "claimant"], name="one_claim_per_user"),
        ]

    def __str__(self):
        return f"{self.claimant} about {self.item.title}"


class Message(models.Model):
    claim = models.ForeignKey(Claim, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    text = models.CharField(max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]

    def __str__(self):
        return self.text[:40]
''')
    o.run("manage.py", "makemigrations", "lostfound", "-n", "claims")
    o.write("lostfound/services/claims.py", '''
"""Creates a claim and saves the best match score with it."""
from lostfound.models import Claim

from .matcher import compare


def best_score(user, item):
    """The best score between this item and the user's own reports of the other kind."""
    scores = [0]
    for mine in user.items.filter(returned=False).exclude(kind=item.kind).select_related("place"):
        lost, found = (mine, item) if mine.kind == "lost" else (item, mine)
        scores.append(compare(lost, found)["score"])
    return max(scores) or None


def make_claim(user, item, message):
    return Claim.objects.create(
        item=item, claimant=user, message=message, score=best_score(user, item)
    )
''')
    o.replace(F, "from .models import Item\n", "from .models import Claim, Item, Message\n")
    o.append(F, '''

class ClaimForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Claim
        fields = ["message"]
        labels = {"message": "How can you show that this is the right item?"}
        help_texts = {"message": "Write a detail that is not in the photo or description."}
        widgets = {"message": forms.Textarea(attrs={"rows": 4})}


class MessageForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Message
        fields = ["text"]
        labels = {"text": "Your message"}
''')
    o.replace(V, "import ItemForm, SignUpForm\nfrom .models import Item\n", "import ClaimForm, ItemForm, MessageForm, SignUpForm\nfrom .models import Claim, Item\n")
    o.replace(V, "import describe_photo\n", "import describe_photo\nfrom .services.claims import make_claim\n")
    o.replace(V, '''    items = Item.objects.select_related("place", "owner")
''', '''    items = Item.objects.filter(returned=False).select_related("place", "owner")
''')
    o.replace(V, '''    others = Item.objects.exclude(owner=request.user)''', '''    others = Item.objects.filter(returned=False).exclude(owner=request.user)''')
    o.append(V, '''

@login_required
@require_POST
def item_returned(request, pk):
    item = get_object_or_404(Item, pk=pk, owner=request.user)
    item.returned = True
    item.save(update_fields=["returned"])
    messages.success(request, "Great! The item is marked as returned.")
    return redirect("item_detail", pk=item.pk)


@login_required
def claim_create(request, pk):
    items = Item.objects.filter(returned=False, owner__isnull=False).exclude(owner=request.user)
    item = get_object_or_404(items, pk=pk)
    old_claim = item.claims.filter(claimant=request.user).first()
    if old_claim:
        return redirect("claim_detail", pk=old_claim.pk)
    form = ClaimForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        claim = make_claim(request.user, item, form.cleaned_data["message"])
        messages.success(request, "Your message was sent.")
        return redirect("claim_detail", pk=claim.pk)
    context = {"form": form, "heading": f"Contact about: {item.title}", "button": "Send"}
    return render(request, "lostfound/form.html", context)


@login_required
def claim_list(request):
    claims = Claim.objects.for_user(request.user).select_related("item", "claimant")
    return render(request, "lostfound/claim_list.html", {"claims": claims})


@login_required
def claim_detail(request, pk):
    claim = get_object_or_404(Claim.objects.for_user(request.user), pk=pk)
    form = MessageForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.instance.claim = claim
        form.instance.sender = request.user
        form.save()
        return redirect("claim_detail", pk=claim.pk)
    context = {"claim": claim, "item": claim.item, "form": form,
               "show_contact": claim.item.contact_visible_to(request.user)}
    return render(request, "lostfound/claim_detail.html", context)


@login_required
@require_POST
def claim_answer(request, pk):
    claim = get_object_or_404(Claim, pk=pk, item__owner=request.user, status="pending")
    claim.status = "accepted" if request.POST.get("answer") == "accept" else "rejected"
    claim.save(update_fields=["status"])
    messages.success(request, f"The claim is {claim.status}.")
    return redirect("claim_detail", pk=claim.pk)
''')
    o.replace("lostfound/urls.py", '''name="item_photo"),
''', '''name="item_photo"),
    path("items/<int:pk>/returned/", views.item_returned, name="item_returned"),
    path("items/<int:pk>/claim/", views.claim_create, name="claim_create"),
    path("claims/", views.claim_list, name="claim_list"),
    path("claims/<int:pk>/", views.claim_detail, name="claim_detail"),
    path("claims/<int:pk>/answer/", views.claim_answer, name="claim_answer"),
''')
    o.write(T + "_status.html", '''
<span class="badge {% if claim.status == 'accepted' %}text-bg-success{% elif claim.status == 'rejected' %}text-bg-danger{% else %}text-bg-warning{% endif %}">
  {{ claim.get_status_display }}
</span>
''')
    o.write(T + "claim_list.html", '''
{% extends "lostfound/base.html" %}

{% block title %}Claims | Lost-and-Found{% endblock %}

{% block content %}
<h1 class="h3">My claims</h1>
<p class="text-secondary">Claims you sent, and claims that others sent about your items.</p>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Date</th><th>Item</th><th>Sent by</th><th>Match</th><th>Status</th><th></th></tr></thead>
    <tbody>
      {% for claim in claims %}
      <tr>
        <td>{{ claim.created_at|date:"d M Y" }}</td>
        <td>{{ claim.item }}</td>
        <td>{% if claim.claimant == user %}You{% else %}{{ claim.claimant.username }}{% endif %}</td>
        <td>{% if claim.score %}<strong>{{ claim.score }}%</strong>{% else %}-{% endif %}</td>
        <td>{% include "lostfound/_status.html" %}</td>
        <td><a href="{% url 'claim_detail' claim.pk %}">Open</a></td>
      </tr>
      {% empty %}
      <tr><td colspan="6">No claims yet. Open an item and choose Contact the owner.</td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>
{% endblock %}
''')
    o.write(T + "claim_detail.html", '''
{% extends "lostfound/base.html" %}

{% block title %}Claim | Lost-and-Found{% endblock %}

{% block content %}
<a href="{% url 'claim_list' %}">Back to my claims</a>
<div class="row g-4 mt-1">
  <div class="col-lg-5">
    <div class="card overflow-hidden">
      {% include "lostfound/_photo.html" %}
      <div class="card-body">
        <h1 class="h4"><a href="{% url 'item_detail' item.pk %}">{{ item }}</a></h1>
        <p>{% include "lostfound/_status.html" %}
          {% if claim.score %}Match score: <strong>{{ claim.score }}%</strong>{% endif %}</p>
        <p class="mb-0"><strong>Contact:</strong>
          {% if show_contact %}{{ item.contact|default:"Not given" }}{% else %}Hidden until the claim is accepted{% endif %}</p>
      </div>
    </div>
    {% if item.owner == user and claim.status == "pending" %}
    <form method="post" action="{% url 'claim_answer' claim.pk %}" class="mt-3">
      {% csrf_token %}
      <button class="btn btn-success" name="answer" value="accept">Accept</button>
      <button class="btn btn-outline-danger" name="answer" value="reject">Reject</button>
      <div class="form-text">If you accept, {{ claim.claimant.username }} can see your contact details.</div>
    </form>
    {% endif %}
  </div>
  <div class="col-lg-7">
    <h2 class="h5">Messages</h2>
    <div class="card card-body mb-3">
      <p><strong>{{ claim.claimant.username }}:</strong> {{ claim.message }}</p>
      {% for message in claim.messages.all %}
      <p><strong>{{ message.sender.username }}:</strong> {{ message.text }}</p>
      {% endfor %}
    </div>
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "lostfound/_fields.html" %}
      <button class="btn btn-brand" type="submit">Send message</button>
    </form>
    <p class="text-secondary small mt-2">Meet in a public place on campus and check the item together.</p>
  </div>
</div>
{% endblock %}
''')
    D = T + "item_detail.html"
    o.replace(D, '''    {% if item.owner == user %}
''', '''    {% if item.returned %}<div class="alert alert-success">This item was returned to its owner.</div>{% endif %}
    {% if item.owner and item.owner != user and not item.returned %}
    <a class="btn btn-brand" href="{% url 'claim_create' item.pk %}">Contact the owner of this report</a>
    {% endif %}
    {% if item.owner == user %}
''')
    o.replace(D, '''    {% if item.photo %}
    <form''', '''    {% if not item.returned %}
    <form method="post" action="{% url 'item_returned' item.pk %}" class="mt-3">
      {% csrf_token %}
      <button class="btn btn-success btn-sm" type="submit">Mark as returned</button>
    </form>
    {% endif %}
    {% if item.photo %}
    <form''')
    nav(o, P, "Claims", "claim_list")
    o.replace("lostfound/admin.py", "import Item, Place", "import Claim, Item, Place")
    o.append("lostfound/admin.py", '''

@admin.register(Claim)
class ClaimAdmin(admin.ModelAdmin):
    list_display = ["item", "claimant", "score", "status", "created_at"]
    list_filter = ["status"]
''')

LESSON = lesson(
    title="Claims and private messages",
    goal="Let a user claim an item, talk with the other person and see the contact only after the claim is accepted.",
    outcomes=["Link two users through one row", "Show a page only to the two people involved", "Change a status safely"],
    analogy="At a real lost-and-found desk you must first describe your item. Only when the clerk agrees do you get it. Accepting a claim is that moment.",
    concepts=[("Claim", "A saved request that joins one item with one user, plus a status."),
              ("Status", "A field that shows the current step: waiting, accepted or rejected."),
              ("UniqueConstraint", "A database rule. Here, one user can claim an item only once.")],
    code=[("lostfound/models.py", "class ClaimQuerySet", 4, "Who may see a claim", ["The person who sent it, or the owner of the item.", "Every claim page starts from this filter."]),
          ("lostfound/models.py", "def contact_visible_to", 6, "When the contact is shown", ["The owner always sees it.", "Another user needs an accepted claim.", "This one function protects every page."]),
          ("lostfound/views.py", "def claim_answer", 6, "Accept or reject", ["The search allows only the item's owner and only a waiting claim.", "So nobody can accept their own claim."])],
    open="http://127.0.0.1:8000/claims/",
    build=["Add `Claim`, `Message` and the `returned` field, then migrate.", "Write `services/claims.py`, which saves the match score too.", "Add the claim form, list and detail pages.", "Add Accept and Reject for the owner.", "Update `contact_visible_to`.", "Add the Mark as returned button."],
    expected=["The other user sees `Hidden until the claim is accepted`", "After Accept, the contact is visible to that user only", "Both people can send messages on the claim page"],
    mistakes=[("`UNIQUE constraint failed` when claiming twice", "Look for an old claim first and open it."),
              ("A third user can open the claim", "Start with `Claim.objects.for_user(request.user)`."),
              ("Accept does nothing", "The button must be inside a POST form and needs a `name` and `value`.")],
    task=["Create a Claim model with a status.", "Let a user send a claim about another user's item.", "Let the item's owner accept or reject it.", "Show the contact only after the claim is accepted.", "Test with two browsers or one private window."],
    done=["The contact is hidden before Accept and visible after it", "A third user gets a 404 for the claim page"],
    extra="Send an email to the owner when a new claim arrives. Use the console email backend.",
    quiz=[("Who can accept a claim?", "Only the owner of the item, and only while it is waiting."),
          ("Why do we use a UniqueConstraint?", "The database itself stops a second claim from the same user."),
          ("Why should a claimant write a hidden detail?", "Anyone can copy what is in the photo, but only the real owner knows the rest.")])
