from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import DiseaseForm, SignUpForm
from .models import Disease


def home(request):
    steps = [
        {"title": "Upload a leaf photo", "text": "One clear leaf, close to the camera."},
        {"title": "Check the colours", "text": "It looks for yellow, brown and white."},
        {"title": "See what is possible", "text": "Read the signs and care tips."},
    ]
    return render(request, "plantcare/home.html", {"steps": steps})


def about(request):
    return render(request, "plantcare/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("disease_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "plantcare/form.html", context)


def disease_list(request):
    diseases = Disease.objects.visible_to(request.user).select_related("crop")
    return render(request, "plantcare/disease_list.html", {"diseases": diseases})


def disease_detail(request, pk):
    disease = get_object_or_404(Disease.objects.visible_to(request.user), pk=pk)
    return render(request, "plantcare/disease_detail.html", {"disease": disease})


@login_required
def disease_create(request):
    form = DiseaseForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        disease = form.save(commit=False)
        disease.owner = request.user
        disease.save()
        messages.success(request, "Disease added.")
        return redirect("disease_detail", pk=disease.pk)
    context = {"form": form, "heading": "Add a disease"}
    return render(request, "plantcare/form.html", context)


@login_required
def disease_update(request, pk):
    disease = get_object_or_404(Disease, pk=pk, owner=request.user)
    form = DiseaseForm(request.POST or None, instance=disease)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Disease updated.")
        return redirect("disease_detail", pk=disease.pk)
    context = {"form": form, "heading": "Edit disease"}
    return render(request, "plantcare/form.html", context)


@login_required
def disease_delete(request, pk):
    disease = get_object_or_404(Disease, pk=pk, owner=request.user)
    if request.method == "POST":
        disease.delete()
        messages.success(request, "Disease deleted.")
        return redirect("disease_list")
    return render(request, "plantcare/confirm_delete.html", {"object": disease})
