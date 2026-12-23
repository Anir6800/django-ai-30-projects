from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CheckForm, ImportForm, ReviewForm, SignUpForm
from .models import Review
from .services.model import join_scores, load_model, predict
from .services.rules import add_points, find_signs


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
    context = {"reviews": Review.objects.visible_to(request.user)}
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
    context = {"form": form, "model": load_model()}
    if request.method == "POST" and form.is_valid():
        review = form.cleaned_data["review"]
        others = Review.objects.visible_to(request.user).exclude(pk=review.pk)
        signs = find_signs(review.text, review.rating, others.values_list("text", flat=True)[:500])
        rule_score, model_score = add_points(signs), predict(review.text)
        context["result"] = {
            "review": review, "signs": signs, "rule_score": rule_score, "model_score": model_score,
            "score": join_scores(rule_score, model_score),
        }
    return render(request, "reviews/check.html", context)
