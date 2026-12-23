from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import NearbyForm, ProblemForm, ProviderForm, SignUpForm
from .models import Provider
from .services.ai import write_request
from .services.nearby import area_map, find_nearby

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
    return render(request, "services_app/provider_list.html", {"providers": providers})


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
    provider = get_object_or_404(Provider, pk=pk)
    form = ProblemForm(request.POST or None)
    context = {"form": form, "provider": provider}
    if request.method == "POST" and form.is_valid():
        category = provider.get_category_display()
        message, source = write_request(category, form.cleaned_data["problem"])
        context.update(message=message, source=source)
    return render(request, "services_app/booking_form.html", context)
