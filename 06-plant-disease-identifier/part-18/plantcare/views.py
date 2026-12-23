from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import DiseaseForm, LeafForm, SignUpForm
from .models import SIGNS, Checkup, Disease, LeafPhoto
from .services.checkup import run_checkup
from .services.stats import dashboard_stats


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
    query = request.GET.get("q", "").strip()
    sign = request.GET.get("sign", "")
    if query:
        diseases = diseases.filter(
            Q(name__icontains=query)
            | Q(crop__name__icontains=query)
            | Q(crop__local_name__icontains=query)
        )
    if sign:
        diseases = diseases.filter(main_sign=sign)
    page = Paginator(diseases, 6).get_page(request.GET.get("page"))
    context = {"page": page, "query": query, "sign": sign, "signs": SIGNS}
    return render(request, "plantcare/disease_list.html", context)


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


def send_photo(photo):
    """Sends a saved photo to the browser."""
    try:
        return FileResponse(photo.open("rb"), content_type="image/jpeg")
    except (FileNotFoundError, ValueError):  # the file is missing or was never added
        raise Http404


@login_required
def leaf_list(request):
    leaves = request.user.leaves.select_related("crop")
    return render(request, "plantcare/leaf_list.html", {"leaves": leaves})


@login_required
def leaf_upload(request):
    form = LeafForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        leaf = form.save(commit=False)
        leaf.owner = request.user
        leaf.save()
        messages.success(request, "Photo uploaded.")
        return redirect("leaf_detail", pk=leaf.pk)
    context = {"form": form, "heading": "Upload a leaf photo", "button": "Upload"}
    return render(request, "plantcare/leaf_upload.html", context)


@login_required
def leaf_detail(request, pk):
    leaf = get_object_or_404(LeafPhoto, pk=pk, owner=request.user)
    return render(request, "plantcare/leaf_detail.html", {"leaf": leaf})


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
    return render(request, "plantcare/confirm_delete.html", {"object": leaf})


@login_required
@require_POST
def leaf_check(request, pk):
    leaf = get_object_or_404(LeafPhoto, pk=pk, owner=request.user)
    checkup = run_checkup(leaf)
    return redirect("checkup_detail", pk=checkup.pk)


@login_required
def checkup_list(request):
    checkups = Checkup.objects.filter(leaf__owner=request.user).select_related("leaf__crop")
    sign = request.GET.get("sign", "")
    if sign:
        checkups = checkups.filter(sign=sign)
    page = Paginator(checkups, 10).get_page(request.GET.get("page"))
    context = {"page": page, "sign": sign, "signs": Checkup.RESULTS}
    return render(request, "plantcare/checkup_list.html", context)


@login_required
def checkup_detail(request, pk):
    checkup = get_object_or_404(Checkup, pk=pk, leaf__owner=request.user)
    diseases = checkup.diseases.all()
    context = {"result": checkup, "leaf": checkup.leaf, "diseases": diseases}
    return render(request, "plantcare/result.html", context)


@login_required
def checkup_delete(request, pk):
    checkup = get_object_or_404(Checkup, pk=pk, leaf__owner=request.user)
    if request.method == "POST":
        checkup.delete()
        messages.success(request, "Result deleted.")
        return redirect("checkup_list")
    return render(request, "plantcare/confirm_delete.html", {"object": checkup})


@login_required
def dashboard(request):
    return render(request, "plantcare/dashboard.html", {"stats": dashboard_stats(request.user)})
