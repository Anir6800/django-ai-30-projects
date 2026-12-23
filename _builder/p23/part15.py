import kit
from text import k

def code(o):
    o = k.ops(o)
    M, V, F = "services_app/models.py", "services_app/views.py", "services_app/forms.py"
    o.replace(M, '''class Review(models.Model):
''', '''class Booking(models.Model):
    class Status(models.TextChoices):
        REQUESTED = "requested", "Waiting for an answer"
        ACCEPTED = "accepted", "Accepted"
        DECLINED = "declined", "Declined"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    HOURS = [(hour, f"{hour:02d}:00") for hour in range(8, 20)]

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookings"
    )
    provider = models.ForeignKey(Provider, on_delete=models.CASCADE, related_name="bookings")
    date = models.DateField()
    hour = models.PositiveSmallIntegerField("time", choices=HOURS, default=10)
    message = models.TextField(max_length=1000)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.REQUESTED)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-hour", "-id"]

    def __str__(self):
        return f"{self.provider} on {self.date:%d %b %Y}"

    @property
    def phone(self):
        """The provider's number is visible only after the provider says yes."""
        return self.provider.phone if self.status in ("accepted", "completed") else ""


class Review(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, null=True, blank=True)
''')
    o.migration("booking")
    o.write("services_app/services/booking.py", '''
"""The steps of a booking: requested -> accepted -> completed -> reviewed."""
from django.utils import timezone

from services_app.models import Booking

Status = Booking.Status

# Who may change what: (who, old status) -> allowed new statuses.
ALLOWED = {
    ("provider", Status.REQUESTED): [Status.ACCEPTED, Status.DECLINED],
    ("customer", Status.REQUESTED): [Status.CANCELLED],
    ("customer", Status.ACCEPTED): [Status.CANCELLED, Status.COMPLETED],
}


def is_busy(provider, date, hour):
    active = [Status.REQUESTED, Status.ACCEPTED, Status.COMPLETED]
    return provider.bookings.filter(date=date, hour=hour, status__in=active).exists()


def first_status(provider):
    """Sample providers have no account, so they say yes at once for practice."""
    return Status.REQUESTED if provider.owner else Status.ACCEPTED


def next_steps(booking, user):
    """The statuses this user may choose now."""
    who = "customer" if user == booking.customer else "provider"
    steps = ALLOWED.get((who, booking.status), [])
    if booking.date > timezone.localdate():  # work in the future cannot be finished
        steps = [step for step in steps if step != Status.COMPLETED]
    return steps


def can_review(booking, user):
    done = booking.status == Status.COMPLETED
    return done and user == booking.customer and not hasattr(booking, "review")
''')
    o.replace(F, "import Category, Provider\n", "import Booking, Category, Provider, Review\nfrom .services.booking import is_busy\n")
    o.replace(F, "from django.contrib.auth.forms import UserCreationForm\n", "from django.contrib.auth.forms import UserCreationForm\nfrom django.utils import timezone\n")
    o.append(F, '''

class BookingForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["date", "hour", "message"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "message": forms.Textarea(attrs={"rows": 5}),
        }

    def __init__(self, *args, provider, **kwargs):
        super().__init__(*args, **kwargs)
        self.provider = provider

    def clean_date(self):
        date = self.cleaned_data["date"]
        if date < timezone.localdate():
            raise forms.ValidationError("Please choose today or a later date.")
        return date

    def clean(self):
        data = super().clean()
        if data.get("date") and is_busy(self.provider, data["date"], data.get("hour")):
            self.add_error("hour", "This time is already taken. Please choose another time.")
        return data


class ReviewForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Review
        fields = ["stars", "comment"]
        widgets = {"stars": forms.Select(choices=[(n, f"{n} of 5") for n in (5, 4, 3, 2, 1)])}
''')
    o.replace(V, "import NearbyForm, ProblemForm, ProviderForm, SignUpForm\nfrom .models import Provider\n", "import BookingForm, NearbyForm, ProblemForm, ProviderForm, ReviewForm, SignUpForm\nfrom .models import Booking, Provider\n")
    o.replace(V, "from .services.nearby", "from .services.booking import can_review, first_status, next_steps\nfrom .services.nearby")
    o.replace(V, "from django.contrib import messages\n", "from datetime import timedelta\n\nfrom django.contrib import messages\n")
    o.replace(V, "from django.shortcuts import get_object_or_404, redirect, render\n", "from django.db.models import Q\nfrom django.shortcuts import get_object_or_404, redirect, render\nfrom django.utils import timezone\nfrom django.views.decorators.http import require_POST\n")
    o.replace(V, '''    provider = get_object_or_404(Provider, pk=pk)
    form = ProblemForm(request.POST or None)
    context = {"form": form, "provider": provider}
    if request.method == "POST" and form.is_valid():
        category = provider.get_category_display()
        message, source = write_request(category, form.cleaned_data["problem"])
        context.update(message=message, source=source)
    return render(request, "services_app/booking_form.html", context)
''', '''    provider = get_object_or_404(Provider.objects.exclude(owner=request.user), pk=pk)
    sending = "message" in request.POST  # the second form was sent
    problem_form = ProblemForm(None if sending else request.POST or None)
    tomorrow = timezone.localdate() + timedelta(days=1)
    booking_form, source = BookingForm(provider=provider, initial={"date": tomorrow}), ""
    if sending:
        booking_form = BookingForm(request.POST, provider=provider)
        if booking_form.is_valid():
            booking = booking_form.save(commit=False)
            booking.customer, booking.provider = request.user, provider
            booking.status = first_status(provider)
            booking.save()
            messages.success(request, "Booking request sent.")
            return redirect("booking_detail", pk=booking.pk)
    elif problem_form.is_valid():
        category = provider.get_category_display()
        text, source = write_request(category, problem_form.cleaned_data["problem"])
        first = {"date": tomorrow, "message": text}
        booking_form = BookingForm(provider=provider, initial=first)
    return render(request, "services_app/booking_form.html", {
        "provider": provider, "problem_form": problem_form,
        "booking_form": booking_form, "source": source,
    })


def my_bookings(user):
    """Bookings where the user is the customer or the provider."""
    return Booking.objects.filter(Q(customer=user) | Q(provider__owner=user))


@login_required
def booking_list(request):
    bookings = my_bookings(request.user).select_related("provider", "customer")
    return render(request, "services_app/booking_list.html", {"bookings": bookings})


@login_required
def booking_detail(request, pk):
    booking = get_object_or_404(my_bookings(request.user), pk=pk)
    return render(request, "services_app/booking_detail.html", {
        "booking": booking, "steps": next_steps(booking, request.user),
        "review_form": ReviewForm() if can_review(booking, request.user) else None,
    })


@login_required
@require_POST
def booking_status(request, pk):
    booking = get_object_or_404(my_bookings(request.user), pk=pk)
    new_status = request.POST.get("status")
    if new_status in next_steps(booking, request.user):
        booking.status = new_status
        booking.save()
        messages.success(request, f"Booking is now: {booking.get_status_display()}")
    else:
        messages.error(request, "This change is not allowed.")
    return redirect("booking_detail", pk=booking.pk)


@login_required
@require_POST
def review_create(request, pk):
    booking = get_object_or_404(my_bookings(request.user), pk=pk)
    form = ReviewForm(request.POST)
    if can_review(booking, request.user) and form.is_valid():
        review = form.save(commit=False)
        review.booking, review.provider = booking, booking.provider
        review.save()
        messages.success(request, "Thank you for your review.")
    else:
        messages.error(request, "You can review only once, after a completed booking.")
    return redirect("booking_detail", pk=booking.pk)
''')
    o.replace("services_app/urls.py", '''name="booking_create"),
''', '''name="booking_create"),
    path("bookings/", views.booking_list, name="booking_list"),
    path("bookings/<int:pk>/", views.booking_detail, name="booking_detail"),
    path("bookings/<int:pk>/status/", views.booking_status, name="booking_status"),
    path("bookings/<int:pk>/review/", views.review_create, name="review_create"),
''')
    o.page("booking_form", "Book", '''
<a href="{% url 'provider_detail' provider.pk %}">Back to {{ provider.name }}</a>
<h1 class="h3 mt-2">Book {{ provider.name }}</h1>
<div class="row g-4">
  <div class="col-lg-5">
    <form method="post" class="card card-body">
      <h2 class="h6">1. Describe the work (optional help)</h2>
      {% csrf_token %}
      {% include "services_app/_fields.html" with form=problem_form %}
      <button class="btn btn-outline-secondary" type="submit">Write my message</button>
    </form>
  </div>
  <div class="col-lg-7">
    <form method="post" class="card card-body" id="booking-form">
      <h2 class="h6">
        2. Check and send
        {% if source %}''' + kit.SOURCE.replace("@v@", "source") + '''{% endif %}
      </h2>
      {% csrf_token %}
      {% include "services_app/_fields.html" with form=booking_form %}
      <button class="btn btn-brand" type="submit">Send booking request</button>
      {% if not provider.owner %}
      <p class="small text-secondary mt-2 mb-0">This is a sample provider. It accepts at once, so you can practise.</p>
      {% endif %}
    </form>
  </div>
</div>''')
    o.page("booking_list", "Bookings", '''
<h1 class="h3">My bookings</h1>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Date</th><th>Provider</th><th>Customer</th><th>Status</th><th></th></tr></thead>
    <tbody>
      {% for booking in bookings %}
      <tr>
        <td>{{ booking.date|date:"d M Y" }}, {{ booking.get_hour_display }}</td>
        <td>{{ booking.provider }}</td>
        <td>{% if booking.customer == user %}Me{% else %}{{ booking.customer.username }}{% endif %}</td>
        <td>{{ booking.get_status_display }}</td>
        <td><a href="{% url 'booking_detail' booking.pk %}">Open</a></td>
      </tr>
      {% empty %}
      <tr><td colspan="5">No bookings yet. <a href="{% url 'nearby' %}">Find a provider</a></td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>''')
    o.page("booking_detail", "Booking", '''
<a href="{% url 'booking_list' %}">Back to my bookings</a>
<div class="card card-body mt-3">
  <h1 class="h3">{{ booking.provider }}</h1>
  <p class="text-secondary">
    {{ booking.date|date:"d M Y" }}, {{ booking.get_hour_display }} |
    <span class="badge text-bg-primary">{{ booking.get_status_display }}</span>
  </p>
  <p>{{ booking.message|linebreaksbr }}</p>
  <p>
    Provider's phone:
    {% if booking.phone %}<strong>{{ booking.phone }}</strong>{% else %}shown after the provider accepts{% endif %}
    {% if not booking.provider.owner %}<span class="badge text-bg-secondary">Sample number, do not call</span>{% endif %}
  </p>
  <div class="d-flex gap-2">
    {% for step in steps %}
    <form method="post" action="{% url 'booking_status' booking.pk %}">
      {% csrf_token %}
      <button class="btn btn-outline-secondary btn-sm" name="status" value="{{ step }}">Mark as {{ step.label|lower }}</button>
    </form>
    {% endfor %}
  </div>
</div>
{% if review_form %}
<form method="post" action="{% url 'review_create' booking.pk %}" class="card card-body mt-3" id="review-form">
  <h2 class="h5">How was the work?</h2>
  {% csrf_token %}
  {% include "services_app/_fields.html" with form=review_form %}
  <button class="btn btn-brand" type="submit">Save review</button>
</form>
{% elif booking.review %}
<div class="card card-body mt-3">
  <h2 class="h5">Review</h2>
  <p class="mb-0"><strong>{{ booking.review.stars }} of 5</strong> {{ booking.review.comment }}</p>
</div>
{% endif %}''')
    o.replace("@T@provider_detail.html", ">Ask for work<", ">Book<")
    o.replace("@T@base.html", '''">Near me</a></li>
''', '''">Near me</a></li>
          {% if user.is_authenticated %}
          <li class="nav-item"><a class="nav-link" href="{% url 'booking_list' %}">Bookings</a></li>
          {% endif %}
''')
    o.replace("services_app/admin.py", "import Area, Provider, Review\n", "import Area, Booking, Provider, Review\n")
    o.append("services_app/admin.py", '''

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ["provider", "customer", "date", "hour", "status"]
    list_filter = ["status"]
''')

LESSON = k.t(dict(
    title="Bookings and honest reviews",
    goal="Send a booking request, follow its status, and allow a review only after the work is completed.",
    outcomes=["Save a booking with a status", "Write rules for who can change what", "Allow only real reviews"],
    analogy="A booking is like a parcel. It moves step by step: packed, sent, delivered. You cannot rate the parcel before it reaches you.",
    concepts=[("Status field", "One word that says where the booking is now."),
              ("Workflow", "The allowed steps and who may take them."),
              ("Verified review", "A review that belongs to a completed booking, so it cannot be invented.")],
    code=[("services_app/services/booking.py", "ALLOWED = {", 5, "The rules in one table", ["The provider accepts or declines.", "The customer cancels or marks the work as completed."]),
          ("services_app/services/booking.py", "def next_steps", 7, "Which buttons to show", ["The page shows only these buttons.", "The view checks the same list again when a button is pressed."]),
          ("services_app/services/booking.py", "def can_review", 3, "Only after completed work", ["Only the customer can review.", "`hasattr` checks if a review already exists."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/bookings/",
    build=["Create the `Booking` model and link `Review` to it.", "Write the rules in `services/booking.py`.", "Create `BookingForm` and `ReviewForm`.", "Write the views, URLs and templates.", "Add Bookings to the menu.", "Book a sample provider for today, complete it and write a review."],
    expected=["A sample provider accepts at once and shows a fake phone number", "A real provider sees Accept and Decline buttons", "The review form appears only after the booking is completed"],
    mistakes=[("The completed button is missing", "Work in the future cannot be finished. Book for today to test it."),
              ("Two bookings at the same time", "Check `is_busy` inside the form's `clean` method."),
              ("Anyone can write a review", "Check `can_review` in the view, not only in the template.")],
    task=["Create a Booking model with date, time, message and status.", "Write a table that says who may change which status.", "Show the phone only after the provider accepts.", "Allow one review for each completed booking."],
    done=["The same time cannot be booked twice", "A review is refused before the work is completed"],
    extra="Let the provider suggest another time.",
    quiz=[("Who can accept a booking?", "Only the owner of the provider."),
          ("When can a customer write a review?", "Once, after the booking is completed."),
          ("Why do we check the rule again in the view?", "A user can send any POST request, even without our button.")]))
