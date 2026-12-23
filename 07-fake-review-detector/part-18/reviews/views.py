from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CheckForm, ImportForm, ReviewForm, SignUpForm
from .models import Check, Review
from .services.checker import run_check
from .services.model import load_model
from .services.stats import dashboard_stats


def home(request):
    steps = [
        {"title": "Add a review", "text": "Type one or import a CSV file."},
        {"title": "Run the check", "text": "Rules and a small model read it."},
        {"title": "See the reasons", "text": "Get a score and every sign found."},
    ]
    return render(request, "reviews/home.html", {"steps": steps})


def about(request):
    return render(request, "reviews/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("review_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "reviews/form.html", context)


def review_list(request):
    reviews = Review.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    if query:
        reviews = reviews.filter(
            Q(product__icontains=query) | Q(text__icontains=query)
        )
    page = Paginator(reviews, 4).get_page(request.GET.get("page"))
    context = {"page": page, "query": query}
    return render(request, "reviews/review_list.html", context)


def review_detail(request, pk):
    review = get_object_or_404(Review.objects.visible_to(request.user), pk=pk)
    return render(request, "reviews/review_detail.html", {"review": review})


@login_required
def review_create(request):
    form = ReviewForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        review = form.save(commit=False)
        review.owner = request.user
        review.save()
        messages.success(request, "Review added.")
        return redirect("review_detail", pk=review.pk)
    return render(request, "reviews/form.html", {"form": form, "heading": "Add a review"})


@login_required
def review_update(request, pk):
    review = get_object_or_404(Review, pk=pk, owner=request.user)
    form = ReviewForm(request.POST or None, instance=review)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Review updated.")
        return redirect("review_detail", pk=review.pk)
    return render(request, "reviews/form.html", {"form": form, "heading": "Edit review"})


@login_required
def review_delete(request, pk):
    review = get_object_or_404(Review, pk=pk, owner=request.user)
    if request.method == "POST":
        review.delete()
        messages.success(request, "Review deleted.")
        return redirect("review_list")
    return render(request, "reviews/confirm_delete.html", {"object": review})


@login_required
def review_import(request):
    form = ImportForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        reviews = [Review(owner=request.user, **row) for row in form.rows]
        Review.objects.bulk_create(reviews)
        messages.success(request, f"{len(reviews)} reviews imported.")
        return redirect("review_list")
    context = {"form": form, "heading": "Import reviews from CSV", "button": "Import"}
    return render(request, "reviews/form.html", context)


@login_required
def check_review(request):
    form = CheckForm(request.POST or None, user=request.user, initial=request.GET)
    if request.method == "POST" and form.is_valid():
        check = run_check(request.user, form.cleaned_data["review"])
        return redirect("check_detail", pk=check.pk)
    return render(request, "reviews/check.html", {"form": form})


@login_required
def check_list(request):
    checks = request.user.checks.select_related("review")
    level = request.GET.get("level", "")
    if level == "low":
        checks = checks.filter(score__lt=30)
    elif level == "medium":
        checks = checks.filter(score__gte=30, score__lt=60)
    elif level == "high":
        checks = checks.filter(score__gte=60)
    page = Paginator(checks, 10).get_page(request.GET.get("page"))
    context = {"page": page, "level": level}
    return render(request, "reviews/check_list.html", context)


@login_required
def check_detail(request, pk):
    check = get_object_or_404(Check, pk=pk, owner=request.user)
    return render(request, "reviews/check_detail.html", {"result": check, "model": load_model()})


@login_required
def check_delete(request, pk):
    check = get_object_or_404(Check, pk=pk, owner=request.user)
    if request.method == "POST":
        check.delete()
        messages.success(request, "Check deleted.")
        return redirect("check_list")
    return render(request, "reviews/confirm_delete.html", {"object": check})


@login_required
def dashboard(request):
    return render(request, "reviews/dashboard.html", {"stats": dashboard_stats(request.user)})
