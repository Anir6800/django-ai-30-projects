from django.shortcuts import get_object_or_404, redirect, render

from .forms import JobForm
from .models import JobDescription


def home(request):
    steps = [
        {"title": "Upload your resume", "text": "PDF or text file."},
        {"title": "Choose a job", "text": "Use a sample or add your own."},
        {"title": "See the gap", "text": "Get a score and missing skills."},
    ]
    # A made-up example for the picture on the home page.
    example = [("Python", True), ("SQL", True), ("Git", True), ("Docker", False), ("Linux", False)]
    return render(request, "analyzer/home.html", {"steps": steps, "example": example})


def about(request):
    return render(request, "analyzer/about.html")


def job_list(request):
    jobs = JobDescription.objects.all()
    return render(request, "analyzer/job_list.html", {"jobs": jobs})


def job_detail(request, pk):
    job = get_object_or_404(JobDescription, pk=pk)
    return render(request, "analyzer/job_detail.html", {"job": job})


def job_create(request):
    form = JobForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        job = form.save()
        return redirect("job_detail", pk=job.pk)
    return render(request, "analyzer/form.html", {"form": form, "heading": "Add a job"})
