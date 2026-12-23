from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import AnswerForm, LeafForm, PlantForm, SignUpForm
from .models import SHAPES, Identification, LeafPhoto, Plant
from .services.search import run_identification
from .services.stats import dashboard_stats


def home(request):
    steps = [
        {"title": "Upload a photo", "text": "One clear leaf, close to the camera."},
        {"title": "Answer four questions", "text": "Shape, edge, size and smell."},
        {"title": "See three matches", "text": "With points and reasons."},
    ]
    return render(request, "plantid/home.html", {"steps": steps})


def about(request):
    return render(request, "plantid/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("plant_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "plantid/form.html", context)


def plant_list(request):
    plants = Plant.objects.visible_to(request.user).select_related("plant_type")
    query = request.GET.get("q", "").strip()
    shape = request.GET.get("shape", "")
    if query:
        plants = plants.filter(
            Q(name__icontains=query)
            | Q(local_name__icontains=query)
            | Q(plant_type__name__icontains=query)
        )
    if shape:
        plants = plants.filter(leaf_shape=shape)
    page = Paginator(plants, 6).get_page(request.GET.get("page"))
    context = {"page": page, "query": query, "shape": shape, "shapes": SHAPES}
    return render(request, "plantid/plant_list.html", context)


def plant_detail(request, pk):
    plant = get_object_or_404(Plant.objects.visible_to(request.user), pk=pk)
    return render(request, "plantid/plant_detail.html", {"plant": plant})


@login_required
def plant_create(request):
    form = PlantForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        plant = form.save(commit=False)
        plant.owner = request.user
        plant.save()
        messages.success(request, "Plant added.")
        return redirect("plant_detail", pk=plant.pk)
    context = {"form": form, "heading": "Add a plant"}
    return render(request, "plantid/form.html", context)


@login_required
def plant_update(request, pk):
    plant = get_object_or_404(Plant, pk=pk, owner=request.user)
    form = PlantForm(request.POST or None, instance=plant)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Plant updated.")
        return redirect("plant_detail", pk=plant.pk)
    context = {"form": form, "heading": "Edit plant"}
    return render(request, "plantid/form.html", context)


@login_required
def plant_delete(request, pk):
    plant = get_object_or_404(Plant, pk=pk, owner=request.user)
    if request.method == "POST":
        plant.delete()
        messages.success(request, "Plant deleted.")
        return redirect("plant_list")
    return render(request, "plantid/confirm_delete.html", {"object": plant})


def send_photo(photo):
    """Sends a saved photo to the browser."""
    try:
        return FileResponse(photo.open("rb"), content_type="image/jpeg")
    except (FileNotFoundError, ValueError):  # the file is missing or was never added
        raise Http404


@login_required
def leaf_list(request):
    return render(request, "plantid/leaf_list.html", {"leaves": request.user.leaves.all()})


@login_required
def leaf_upload(request):
    form = LeafForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        leaf = form.save(commit=False)
        leaf.owner = request.user
        leaf.save()
        messages.success(request, "Photo uploaded.")
        return redirect("leaf_detail", pk=leaf.pk)
    return render(request, "plantid/leaf_upload.html", {"form": form})


@login_required
def leaf_detail(request, pk):
    leaf = get_object_or_404(LeafPhoto, pk=pk, owner=request.user)
    return render(request, "plantid/leaf_detail.html", {"leaf": leaf})


@login_required
def leaf_update(request, pk):
    leaf = get_object_or_404(LeafPhoto, pk=pk, owner=request.user)
    form = AnswerForm(request.POST or None, instance=leaf)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("leaf_detail", pk=leaf.pk)
    return render(request, "plantid/form.html", {"form": form, "heading": "Change your answers"})


@login_required
def leaf_photo(request, pk):
    return send_photo(get_object_or_404(LeafPhoto, pk=pk, owner=request.user).photo)


@login_required
def leaf_delete(request, pk):
    leaf = get_object_or_404(LeafPhoto, pk=pk, owner=request.user)
    if request.method == "POST":
        leaf.photo.delete(save=False)  # remove the file from the disk too
        leaf.delete()
        messages.success(request, "Photo deleted.")
        return redirect("leaf_list")
    return render(request, "plantid/confirm_delete.html", {"object": leaf})


@login_required
@require_POST
def leaf_identify(request, pk):
    leaf = get_object_or_404(LeafPhoto, pk=pk, owner=request.user)
    result = run_identification(leaf)
    return redirect("result_detail", pk=result.pk)


@login_required
def result_list(request):
    results = Identification.objects.filter(leaf__owner=request.user)
    results = results.select_related("leaf", "chosen_plant").prefetch_related("matches__plant")
    confidence = request.GET.get("confidence", "")
    if confidence:
        results = results.filter(confidence=confidence)
    page = Paginator(results, 10).get_page(request.GET.get("page"))
    context = {"page": page, "confidence": confidence, "levels": Identification.CONFIDENCE}
    return render(request, "plantid/result_list.html", context)


@login_required
def result_detail(request, pk):
    result = get_object_or_404(Identification, pk=pk, leaf__owner=request.user)
    matches = result.matches.select_related("plant")
    context = {"result": result, "leaf": result.leaf, "matches": matches}
    return render(request, "plantid/result.html", context)


@login_required
@require_POST
def result_choose(request, pk, match_pk):
    result = get_object_or_404(Identification, pk=pk, leaf__owner=request.user)
    match = get_object_or_404(result.matches, pk=match_pk)
    result.chosen_plant = match.plant
    result.save(update_fields=["chosen_plant"])
    messages.success(request, f"Saved: this is {match.plant}.")
    return redirect("result_detail", pk=result.pk)


@login_required
def result_delete(request, pk):
    result = get_object_or_404(Identification, pk=pk, leaf__owner=request.user)
    if request.method == "POST":
        result.delete()
        messages.success(request, "Result deleted.")
        return redirect("result_list")
    return render(request, "plantid/confirm_delete.html", {"object": result})


@login_required
def dashboard(request):
    return render(request, "plantid/dashboard.html", {"stats": dashboard_stats(request.user)})
