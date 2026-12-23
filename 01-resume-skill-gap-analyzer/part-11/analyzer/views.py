from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import JobForm, SignUpForm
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


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("job_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "analyzer/form.html", context)


def job_list(request):
    jobs = JobDescription.objects.visible_to(request.user)
    return render(request, "analyzer/job_list.html", {"jobs": jobs})


def job_detail(request, pk):
    job = get_object_or_404(JobDescription.objects.visible_to(request.user), pk=pk)
    return render(request, "analyzer/job_detail.html", {"job": job})


@login_required
def job_create(request):
    form = JobForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        job = form.save(commit=False)
        job.owner = request.user
        job.save()
        messages.success(request, "Job added.")
        return redirect("job_detail", pk=job.pk)
    return render(request, "analyzer/form.html", {"form": form, "heading": "Add a job"})


@login_required
def job_update(request, pk):
    job = get_object_or_404(JobDescription, pk=pk, owner=request.user)
    form = JobForm(request.POST or None, instance=job)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Job updated.")
        return redirect("job_detail", pk=job.pk)
    return render(request, "analyzer/form.html", {"form": form, "heading": "Edit job"})


@login_required
def job_delete(request, pk):
    job = get_object_or_404(JobDescription, pk=pk, owner=request.user)
    if request.method == "POST":
        job.delete()
        messages.success(request, "Job deleted.")
        return redirect("job_list")
    return render(request, "analyzer/confirm_delete.html", {"object": job})
