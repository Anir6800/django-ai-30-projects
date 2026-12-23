from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import DonorForm, SignUpForm
from .models import Donor


def home(request):
    steps = [
        {"title": "Add the need", "text": "Blood group, date and hospital."},
        {"title": "See matching donors", "text": "Nearest donors come first."},
        {"title": "Ask politely", "text": "The phone is shown only after a yes."},
    ]
    return render(request, "donors/home.html", {"steps": steps})


def about(request):
    return render(request, "donors/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("donor_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "donors/form.html", context)


@login_required
def donor_list(request):
    donors = Donor.objects.visible_to(request.user).select_related("area")
    return render(request, "donors/donor_list.html", {"donors": donors})


@login_required
def donor_detail(request, pk):
    donor = get_object_or_404(Donor.objects.visible_to(request.user), pk=pk)
    return render(request, "donors/donor_detail.html", {"donor": donor})


@login_required
def donor_create(request):
    mine = Donor.objects.filter(owner=request.user).first()
    if mine:  # one account has only one donor profile
        return redirect("donor_update", pk=mine.pk)
    form = DonorForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        donor = form.save(commit=False)
        donor.owner = request.user
        donor.save()
        messages.success(request, "Donor added.")
        return redirect("donor_detail", pk=donor.pk)
    context = {"form": form, "heading": "Become a donor"}
    return render(request, "donors/form.html", context)


@login_required
def donor_update(request, pk):
    donor = get_object_or_404(Donor, pk=pk, owner=request.user)
    form = DonorForm(request.POST or None, instance=donor)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Donor updated.")
        return redirect("donor_detail", pk=donor.pk)
    context = {"form": form, "heading": "Edit donor"}
    return render(request, "donors/form.html", context)


@login_required
def donor_delete(request, pk):
    donor = get_object_or_404(Donor, pk=pk, owner=request.user)
    if request.method == "POST":
        donor.delete()
        messages.success(request, "Donor deleted.")
        return redirect("donor_list")
    return render(request, "donors/confirm_delete.html", {"object": donor})
