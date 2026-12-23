from common import lesson, nav
from text import P

T = "market/templates/market/"

def code(o):
    M, V, F = "market/models.py", "market/views.py", "market/forms.py"
    o.replace(M, "from django.db import models\n", "from django.db import models\nfrom django.db.models import Q\n")
    o.replace(M, '''    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
''', '''    status = models.CharField(
        max_length=10, choices=PRODUCT_STATUSES, default="available", editable=False,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
''')
    o.replace(M, '''class Product(models.Model):''', '''PRODUCT_STATUSES = [("available", "Available"), ("reserved", "Reserved"), ("sold", "Sold")]


class Product(models.Model):''')
    o.append(M, '''

class OfferQuerySet(models.QuerySet):
    def for_user(self, user):
        """Offers the user made, and offers on the user's products."""
        return self.filter(Q(buyer=user) | Q(product__owner=user))


class Offer(models.Model):
    STATUSES = [("open", "Open"), ("accepted", "Accepted"),
                ("paid", "Paid (practice)"), ("closed", "Closed")]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="offers")
    buyer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="offers"
    )
    amount = models.PositiveIntegerField()
    status = models.CharField(max_length=10, choices=STATUSES, default="open")
    waiting_for_seller = models.BooleanField(default=True)  # False: the buyer must answer
    created_at = models.DateTimeField(auto_now_add=True)

    objects = OfferQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Offer for {self.product}"

    def next_person(self):
        """The user who must answer now."""
        return self.product.owner if self.waiting_for_seller else self.buyer


class OfferStep(models.Model):
    """One line in the history of an offer."""

    offer = models.ForeignKey(Offer, on_delete=models.CASCADE, related_name="steps")
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    text = models.CharField(max_length=80)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]
''')
    o.run("manage.py", "makemigrations", "market", "-n", "offers")
    o.write("market/services/offers.py", '''
"""The rules for offers. Pages and the API use the same functions."""
from django.db import transaction

from market.models import Offer


class OfferError(Exception):
    """A rule we can explain to the user."""


def check_amount(product, amount):
    if not 1 <= amount <= product.price:
        raise OfferError(f"The offer must be between Rs 1 and Rs {product.price}.")


@transaction.atomic
def make_offer(buyer, product, amount):
    if product.owner is None or product.owner == buyer or product.status != "available":
        raise OfferError("You cannot make an offer on this product.")
    if product.offers.filter(buyer=buyer, status="open").exists():
        raise OfferError("You already have an open offer for this product.")
    check_amount(product, amount)
    offer = Offer.objects.create(product=product, buyer=buyer, amount=amount)
    offer.steps.create(sender=buyer, text=f"Offered Rs {amount}")
    return offer


def check_turn(offer, user):
    if offer.status != "open" or offer.next_person() != user:
        raise OfferError("It is not your turn to answer.")


@transaction.atomic
def counter(offer, user, amount):
    """Sends a new price back. Then the other person must answer."""
    check_turn(offer, user)
    check_amount(offer.product, amount)
    offer.amount = amount
    offer.waiting_for_seller = not offer.waiting_for_seller
    offer.save()
    offer.steps.create(sender=user, text=f"Asked for Rs {amount}")


@transaction.atomic
def accept(offer, user):
    check_turn(offer, user)
    if offer.product.status != "available":
        raise OfferError("This product is already reserved or sold.")
    set_status(offer, "accepted", "reserved")
    offer.steps.create(sender=user, text=f"Accepted Rs {offer.amount}")


@transaction.atomic
def close(offer, user):
    """Buyer or seller stops. A reserved product becomes available again."""
    if offer.status not in ("open", "accepted"):
        raise OfferError("This offer is already finished.")
    product_status = "available" if offer.status == "accepted" else offer.product.status
    set_status(offer, "closed", product_status)
    offer.steps.create(sender=user, text="Closed the offer")


@transaction.atomic
def pretend_pay(offer, user):
    """Practice only. No money moves and we never ask for card or UPI details."""
    if offer.buyer != user or offer.status != "accepted":
        raise OfferError("Only the buyer of an accepted offer can do this.")
    set_status(offer, "paid", "sold")
    offer.steps.create(sender=user, text=f"Practice payment of Rs {offer.amount}")
    offer.product.offers.filter(status="open").update(status="closed")


def set_status(offer, offer_status, product_status):
    offer.status = offer_status
    offer.save()
    offer.product.status = product_status
    offer.product.save(update_fields=["status"])
''')
    o.append(F, '''

class OfferForm(BootstrapMixin, forms.Form):
    amount = forms.IntegerField(min_value=1, label="Your price", help_text="In rupees")
''')
    o.replace(V, "import PhotoForm, ProductForm,", "import OfferForm, PhotoForm, ProductForm,")
    o.replace(V, "from .models import Product, ProductPhoto\n", "from .models import Offer, Product, ProductPhoto\nfrom .services import offers as offer_rules\n")
    # the seller must not change or remove a product while a buyer waits for it
    o.append(V, '''

@login_required
def offer_create(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = OfferForm(request.POST or None, initial={"amount": product.price})
    if request.method == "POST" and form.is_valid():
        try:
            offer = offer_rules.make_offer(request.user, product, form.cleaned_data["amount"])
            return redirect("offer_detail", pk=offer.pk)
        except offer_rules.OfferError as error:
            form.add_error("amount", str(error))
    context = {"form": form, "heading": f"Offer for: {product.title}", "button": "Send offer"}
    return render(request, "market/form.html", context)


@login_required
def offer_list(request):
    offers = Offer.objects.for_user(request.user).select_related("product__owner", "buyer")
    return render(request, "market/offer_list.html", {"offers": offers})


@login_required
def offer_detail(request, pk):
    offer = get_object_or_404(Offer.objects.for_user(request.user), pk=pk)
    context = {
        "offer": offer, "product": offer.product, "form": OfferForm(),
        "my_turn": offer.status == "open" and offer.next_person() == request.user,
        "show_contact": offer.status in ("accepted", "paid"),
    }
    return render(request, "market/offer_detail.html", context)


@login_required
@require_POST
def offer_answer(request, pk):
    """The buttons Accept, Close and Send new price on the offer page."""
    offer = get_object_or_404(Offer.objects.for_user(request.user), pk=pk)
    action = request.POST.get("action")
    form = OfferForm(request.POST)
    try:
        if action == "accept":
            offer_rules.accept(offer, request.user)
        elif action == "close":
            offer_rules.close(offer, request.user)
        elif form.is_valid():
            offer_rules.counter(offer, request.user, form.cleaned_data["amount"])
        else:
            messages.error(request, "Please write a price in rupees.")
    except offer_rules.OfferError as error:
        messages.error(request, str(error))
    return redirect("offer_detail", pk=offer.pk)


@login_required
def offer_pay(request, pk):
    offer = get_object_or_404(Offer, pk=pk, buyer=request.user, status="accepted")
    if request.method == "POST":
        offer_rules.pretend_pay(offer, request.user)
        messages.success(request, "Practice payment done. No real money was moved.")
        return redirect("offer_detail", pk=offer.pk)
    return render(request, "market/offer_pay.html", {"offer": offer})
''')
    o.replace(V, '''    if request.method == "POST":
        for photo in product.photos.all():''', '''    if product.status == "reserved":
        messages.error(request, "This product is reserved for a buyer. Close the offer first.")
        return redirect("product_detail", pk=product.pk)
    if request.method == "POST":
        for photo in product.photos.all():''')
    o.replace("market/urls.py", '''    path("compare/", ''', '''    path("products/<int:pk>/offer/", views.offer_create, name="offer_create"),
    path("offers/", views.offer_list, name="offer_list"),
    path("offers/<int:pk>/", views.offer_detail, name="offer_detail"),
    path("offers/<int:pk>/answer/", views.offer_answer, name="offer_answer"),
    path("offers/<int:pk>/pay/", views.offer_pay, name="offer_pay"),
    path("compare/", ''')
    o.write(T + "_status.html", '''
<span class="badge {% if status == 'paid' or status == 'sold' %}text-bg-success{% elif status == 'accepted' or status == 'reserved' %}text-bg-primary{% elif status == 'open' %}text-bg-warning{% else %}text-bg-secondary{% endif %}">
  {{ label }}
</span>
''')
    o.write(T + "offer_list.html", '''
{% extends "market/base.html" %}
{% load humanize %}

{% block title %}Offers | Campus Bazaar{% endblock %}

{% block content %}
<h1 class="h3">Offers</h1>
<p class="text-secondary">Offers you made, and offers on your products.</p>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Date</th><th>Product</th><th>Buyer</th><th>Price</th><th>Status</th><th>Next</th><th></th></tr></thead>
    <tbody>
      {% for offer in offers %}
      <tr>
        <td>{{ offer.created_at|date:"d M Y" }}</td>
        <td>{{ offer.product }}</td>
        <td>{% if offer.buyer == user %}You{% else %}{{ offer.buyer.username }}{% endif %}</td>
        <td>Rs {{ offer.amount|intcomma }}</td>
        <td>{% include "market/_status.html" with status=offer.status label=offer.get_status_display %}</td>
        <td>{% if offer.status == "open" %}{% if offer.next_person == user %}<strong>Your turn</strong>{% else %}Waiting{% endif %}{% else %}-{% endif %}</td>
        <td><a href="{% url 'offer_detail' offer.pk %}">Open</a></td>
      </tr>
      {% empty %}
      <tr><td colspan="7">No offers yet. Open a product of another user and click Make an offer.</td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>
{% endblock %}
''')
    o.write(T + "offer_detail.html", '''
{% extends "market/base.html" %}
{% load humanize %}

{% block title %}Offer | Campus Bazaar{% endblock %}

{% block content %}
<a href="{% url 'offer_list' %}">Back to offers</a>
<div class="row g-4 mt-1">
  <div class="col-lg-5">
    <div class="card overflow-hidden">
      {% include "market/_photo.html" %}
      <div class="card-body">
        <h1 class="h4"><a href="{% url 'product_detail' product.pk %}">{{ product.title }}</a></h1>
        <p class="mb-1">Asking price: Rs {{ product.price|intcomma }}</p>
        <p class="mb-1">Seller: {{ product.owner.username }} | Buyer: {{ offer.buyer.username }}</p>
        <p class="mb-0"><strong>Contact of the seller:</strong>
          {% if show_contact %}{{ product.contact|default:"Not given" }}{% else %}Hidden until an offer is accepted{% endif %}</p>
      </div>
    </div>
  </div>
  <div class="col-lg-7">
    <div class="card card-body mb-3">
      <div class="d-flex justify-content-between align-items-center">
        <span class="fs-3 fw-semibold">Rs {{ offer.amount|intcomma }}</span>
        {% include "market/_status.html" with status=offer.status label=offer.get_status_display %}
      </div>
      <ul class="mb-0">
        {% for step in offer.steps.all %}
        <li><strong>{{ step.sender.username }}</strong>: {{ step.text }}
          <span class="text-secondary small">{{ step.created_at|date:"d M, h:i A" }}</span></li>
        {% endfor %}
      </ul>
    </div>
    {% if my_turn %}
    <form method="post" action="{% url 'offer_answer' offer.pk %}" class="mb-3">
      {% csrf_token %}
      <button class="btn btn-success" name="action" value="accept">Accept Rs {{ offer.amount|intcomma }}</button>
    </form>
    <form method="post" action="{% url 'offer_answer' offer.pk %}" class="card card-body mb-3">
      {% csrf_token %}
      {% include "market/_fields.html" %}
      <button class="btn btn-outline-secondary" name="action" value="counter">Send new price</button>
    </form>
    {% elif offer.status == "open" %}
    <p>Waiting for an answer from {{ offer.next_person.username }}.</p>
    {% elif offer.status == "accepted" %}
    <p>Meet in a public place on campus. Check the item before you pay.</p>
    {% if offer.buyer == user %}<a class="btn btn-brand mb-3" href="{% url 'offer_pay' offer.pk %}">Go to practice payment</a>{% endif %}
    {% elif offer.status == "paid" %}
    <p class="alert alert-success">Sold. Receipt number: PRACTICE-{{ offer.pk }}. No real money was moved.</p>
    {% endif %}
    {% if offer.status == "open" or offer.status == "accepted" %}
    <form method="post" action="{% url 'offer_answer' offer.pk %}">
      {% csrf_token %}
      <button class="btn btn-outline-danger btn-sm" name="action" value="close">Close this offer</button>
    </form>
    {% endif %}
  </div>
</div>
{% endblock %}
''')
    o.write(T + "offer_pay.html", '''
{% extends "market/base.html" %}
{% load humanize %}

{% block title %}Practice payment | Campus Bazaar{% endblock %}

{% block content %}
<div class="row justify-content-center">
  <div class="col-lg-6">
    <h1 class="h3">Practice payment</h1>
    <div class="alert alert-warning">
      <strong>This is not a real payment.</strong> No money moves.
      This app never asks for card, bank, UPI or OTP details.
    </div>
    <div class="card card-body">
      <p>{{ offer.product }}</p>
      <p class="fs-3 fw-semibold">Rs {{ offer.amount|intcomma }}</p>
      <form method="post">
        {% csrf_token %}
        <button class="btn btn-brand" type="submit">Pretend to pay</button>
        <a class="btn btn-outline-secondary" href="{% url 'offer_detail' offer.pk %}">Back</a>
      </form>
    </div>
  </div>
</div>
{% endblock %}
''')
    D, L = T + "product_detail.html", T + "product_list.html"
    status = '''{% if product.status != "available" %}{% include "market/_status.html" with status=product.status label=product.get_status_display %}{% endif %}
'''
    o.replace(D, '''    {% include "market/_seller.html" %}
''', '''    {% include "market/_seller.html" %}
    ''' + status)
    o.replace(L, '''        {% include "market/_seller.html" %}
''', '''        {% include "market/_seller.html" %}
        ''' + status)
    o.replace(D, '''    <form method="post" action="{% url 'compare_change' product.pk %}" class="mb-3">''', '''    {% if product.owner is None %}
    <p class="small text-secondary">This is a sample product, so nobody can answer an offer.</p>
    {% elif product.owner != user and product.status == "available" %}
    <p><a class="btn btn-brand" href="{% url 'offer_create' product.pk %}">Make an offer</a></p>
    {% endif %}
    <form method="post" action="{% url 'compare_change' product.pk %}" class="mb-3">''')
    nav(o, P, "Offers", "offer_list")
    o.replace("market/admin.py", "import Category, Product, ProductPhoto\n", "import Category, Offer, Product, ProductPhoto\n")
    o.replace("market/admin.py", '"condition", "price", "created_at"]', '"condition", "price", "status"]')
    o.append("market/admin.py", '''

@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display = ["product", "buyer", "amount", "status", "created_at"]
    list_filter = ["status"]
''')

LESSON = lesson(
    title="Offers, counter-offers and practice payment",
    goal="Let buyer and seller agree on a price with offers, and finish with a clearly marked practice payment.",
    outcomes=["Follow a process with statuses", "Check whose turn it is", "Save several changes together with a transaction"],
    analogy="It is like bargaining in a market. You say 500, the seller says 650, you say 600. Each person speaks in turn, and it ends when one says yes.",
    concepts=[("Status", "A field that shows the current step: open, accepted, paid or closed."),
              ("Turn", "Only the person who must answer now can accept or send a new price."),
              ("Transaction", "All changes are saved together, or none of them.")],
    code=[("market/services/offers.py", "def counter", 8, "Send a new price back", ["First we check the turn and the amount.", "`not` changes the turn to the other person.", "Every step is saved in the history."]),
          ("market/services/offers.py", "def accept", 6, "Accept the price", ["The product must still be available.", "Now it is reserved, so nobody else can buy it."]),
          ("market/services/offers.py", "def pretend_pay", 7, "A practice payment", ["We never ask for card, UPI or OTP details.", "A real shop must use a payment company and its test mode first."])],
    open="http://127.0.0.1:8000/offers/",
    build=["Add the product status, `Offer` and `OfferStep`, then migrate.", "Write all rules in `services/offers.py`.", "Write the five offer views and URLs.", "Create the list, detail and payment templates.", "Show the contact only after an accepted offer.", "Test with two browsers or one private window."],
    expected=["Buyer and seller see the same history of prices", "The contact is hidden until the offer is accepted", "After the practice payment the product is marked Sold"],
    mistakes=[("`It is not your turn to answer.`", "Log in as the other user. This rule is correct."),
              ("A third user can open the offer", "Start with `Offer.objects.for_user(request.user)`."),
              ("There is no Make an offer button", "Sample products and your own products do not have it.")],
    task=["Create an Offer model with an amount and a status.", "Let the buyer make an offer.", "Let both sides accept, close or send a new price in turn.", "Show the contact only after an accepted offer.", "Add a practice payment page with a clear warning."],
    done=["Two users agree on a price after one counter-offer", "The practice payment page has no card or UPI field"],
    extra="Close an open offer automatically when it is older than 7 days.",
    quiz=[("Who can accept an offer?", "Only the person whose turn it is: the seller or the buyer."),
          ("What does transaction.atomic do?", "It saves all changes together, or none of them if there is an error."),
          ("Why do we not build a card form?", "Card data is very sensitive. Only a payment company should handle it.")])
