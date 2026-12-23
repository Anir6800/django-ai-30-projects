from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ProviderForm, SignUpForm
from .models import Provider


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
    providers = Provider.objects.select_related("area", "owner")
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
