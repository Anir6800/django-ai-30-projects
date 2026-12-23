from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import PetForm, SignUpForm
from .models import Pet


def home(request):
    steps = [
        {"title": "Add your pet", "text": "Name, kind, birthday and weight."},
        {"title": "Set reminders", "text": "Once, daily, weekly, monthly or yearly."},
        {"title": "Mark it as done", "text": "The next date is calculated for you."},
    ]
    return render(request, "pets/home.html", {"steps": steps})


def about(request):
    return render(request, "pets/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("pet_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "pets/form.html", context)


def pet_list(request):
    pets = Pet.objects.visible_to(request.user)
    return render(request, "pets/pet_list.html", {"pets": pets})


def pet_detail(request, pk):
    pet = get_object_or_404(Pet.objects.visible_to(request.user), pk=pk)
    return render(request, "pets/pet_detail.html", {"pet": pet})


@login_required
def pet_create(request):
    form = PetForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        pet = form.save(commit=False)
        pet.owner = request.user
        pet.save()
        messages.success(request, "Pet added.")
        return redirect("pet_detail", pk=pet.pk)
    context = {"form": form, "heading": "Add a pet"}
    return render(request, "pets/form.html", context)


@login_required
def pet_update(request, pk):
    pet = get_object_or_404(Pet, pk=pk, owner=request.user)
    form = PetForm(request.POST or None, instance=pet)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Pet updated.")
        return redirect("pet_detail", pk=pet.pk)
    context = {"form": form, "heading": "Edit pet"}
    return render(request, "pets/form.html", context)


@login_required
def pet_delete(request, pk):
    pet = get_object_or_404(Pet, pk=pk, owner=request.user)
    if request.method == "POST":
        pet.delete()
        messages.success(request, "Pet deleted.")
        return redirect("pet_list")
    return render(request, "pets/confirm_delete.html", {"object": pet})
