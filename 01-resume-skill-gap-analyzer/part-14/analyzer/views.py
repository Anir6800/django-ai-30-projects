from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import AnalyzeForm, JobForm, ResumeForm, SignUpForm
from .models import JobDescription, Resume, Skill
from .services.ai import get_advice
from .services.matcher import compare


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


@login_required
def resume_list(request):
    return render(request, "analyzer/resume_list.html", {"resumes": request.user.resumes.all()})


@login_required
def resume_upload(request):
    form = ResumeForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        resume = form.save(commit=False)
        resume.owner = request.user
        resume.save()
        messages.success(request, "Resume uploaded and read.")
        return redirect("resume_detail", pk=resume.pk)
    context = {"form": form, "heading": "Upload a resume", "button": "Upload"}
    return render(request, "analyzer/form.html", context)


@login_required
def resume_detail(request, pk):
    resume = get_object_or_404(Resume, pk=pk, owner=request.user)
    return render(request, "analyzer/resume_detail.html", {"resume": resume})


@login_required
def resume_delete(request, pk):
    resume = get_object_or_404(Resume, pk=pk, owner=request.user)
    if request.method == "POST":
        resume.file.delete(save=False)  # remove the file from the disk too
        resume.delete()
        messages.success(request, "Resume deleted.")
        return redirect("resume_list")
    return render(request, "analyzer/confirm_delete.html", {"object": resume})


@login_required
def analyze(request):
    form = AnalyzeForm(request.POST or None, user=request.user)
    context = {"form": form}
    if request.method == "POST" and form.is_valid():
        resume, job = form.cleaned_data["resume"], form.cleaned_data["job"]
        context["job"] = job
        result = compare(resume.text, job.description, Skill.objects.all())
        advice, source = get_advice(job.title, result)
        context["result"] = {**result, "advice": advice, "advice_source": source}
    return render(request, "analyzer/analyze.html", context)
