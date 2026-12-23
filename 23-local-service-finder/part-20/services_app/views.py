from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import BookingForm, NearbyForm, ProblemForm, ProviderForm, ReviewForm, SignUpForm
from .models import Booking, Category, Provider
from .services.ai import write_request
from .services.booking import can_review, first_status, next_steps
from .services.nearby import area_map, find_nearby
from .services.stats import dashboard_stats

# The first search starts in the middle of the city.
CITY_CENTER = {"lat": 23.03, "lng": 72.578, "max_km": 10}


def home(request):
    steps = [
        {"title": "Choose a service", "text": "Tutor, electrician, plumber and more."},
        {"title": "Compare nearby workers", "text": "See distance, rating and price."},
        {"title": "Book and review", "text": "Send a request and rate the work."},
    ]
    return render(request, "services_app/home.html", {"steps": steps})


def about(request):
    return render(request, "services_app/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("provider_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "services_app/form.html", context)


def provider_list(request):
    providers = Provider.objects.select_related("area", "owner").prefetch_related("reviews")
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    if query:
        providers = providers.filter(
            Q(name__icontains=query)
            | Q(about__icontains=query)
            | Q(area__name__icontains=query)
        )
    if category:
        providers = providers.filter(category=category)
    if request.GET.get("sort") == "price":
        providers = providers.order_by("rate")
    page = Paginator(providers, 9).get_page(request.GET.get("page"))
    return render(request, "services_app/provider_list.html", {
        "page": page, "query": query, "category": category,
        "categories": Category.choices, "sort": request.GET.get("sort", ""),
    })


def provider_detail(request, pk):
    provider = get_object_or_404(Provider, pk=pk)
    return render(request, "services_app/provider_detail.html", {"provider": provider})


@login_required
def provider_create(request):
    form = ProviderForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        provider = form.save(commit=False)
        provider.owner = request.user
        provider.save()
        messages.success(request, "Provider added.")
        return redirect("provider_detail", pk=provider.pk)
    context = {"form": form, "heading": "Offer a service"}
    return render(request, "services_app/form.html", context)


@login_required
def provider_update(request, pk):
    provider = get_object_or_404(Provider, pk=pk, owner=request.user)
    form = ProviderForm(request.POST or None, instance=provider)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Provider updated.")
        return redirect("provider_detail", pk=provider.pk)
    context = {"form": form, "heading": "Edit provider"}
    return render(request, "services_app/form.html", context)


@login_required
def provider_delete(request, pk):
    provider = get_object_or_404(Provider, pk=pk, owner=request.user)
    if request.method == "POST":
        provider.delete()
        messages.success(request, "Provider deleted.")
        return redirect("provider_list")
    return render(request, "services_app/confirm_delete.html", {"object": provider})


def nearby(request):
    form = NearbyForm(request.GET if "lat" in request.GET else CITY_CENTER)
    results, center = [], CITY_CENTER
    if form.is_valid():
        center = form.cleaned_data
        results = find_nearby(**center)
    return render(request, "services_app/nearby.html", {
        "form": form, "results": results,
        "map_data": area_map(center["lat"], center["lng"], results),
    })


@login_required
def booking_create(request, pk):
    provider = get_object_or_404(Provider.objects.exclude(owner=request.user), pk=pk)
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
    status = request.GET.get("status", "")
    if status:
        bookings = bookings.filter(status=status)
    page = Paginator(bookings, 10).get_page(request.GET.get("page"))
    return render(request, "services_app/booking_list.html", {
        "page": page, "status": status, "statuses": Booking.Status.choices,
    })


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


@login_required
def dashboard(request):
    return render(request, "services_app/dashboard.html", {"stats": dashboard_stats(request.user)})
