from django.shortcuts import get_object_or_404, redirect, render

from .forms import ReviewForm
from .models import Review


def home(request):
    steps = [
        {"title": "Add a review", "text": "Type one or import a CSV file."},
        {"title": "Run the check", "text": "Rules and a small model read it."},
        {"title": "See the reasons", "text": "Get a score and every sign found."},
    ]
    return render(request, "reviews/home.html", {"steps": steps})


def about(request):
    return render(request, "reviews/about.html")


def review_list(request):
    context = {"reviews": Review.objects.all()}
    return render(request, "reviews/review_list.html", context)


def review_detail(request, pk):
    review = get_object_or_404(Review, pk=pk)
    return render(request, "reviews/review_detail.html", {"review": review})


def review_create(request):
    form = ReviewForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        review = form.save()
        return redirect("review_detail", pk=review.pk)
    return render(request, "reviews/form.html", {"form": form, "heading": "Add a review"})
