from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import AnalyzeForm, JobForm, ResumeForm, SignUpForm
from .models import Analysis, JobDescription, Resume
from .services.analysis import renew_advice, run_analysis
from .services.stats import dashboard_stats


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
    query = request.GET.get("q", "").strip()
    if query:
        jobs = jobs.filter(
            Q(title__icontains=query)
            | Q(company__icontains=query)
            | Q(description__icontains=query)
        )
    page = Paginator(jobs, 4).get_page(request.GET.get("page"))
    return render(request, "analyzer/job_list.html", {"page": page, "query": query})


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
    if request.method == "POST" and form.is_valid():
        analysis = run_analysis(request.user, **form.cleaned_data)
        return redirect("analysis_detail", pk=analysis.pk)
    return render(request, "analyzer/analyze.html", {"form": form})


@login_required
def analysis_list(request):
    analyses = request.user.analyses.select_related("job", "resume")
    level = request.GET.get("level", "")
    if level == "low":
        analyses = analyses.filter(score__lt=40)
    elif level == "medium":
        analyses = analyses.filter(score__gte=40, score__lt=70)
    elif level == "high":
        analyses = analyses.filter(score__gte=70)
    page = Paginator(analyses, 10).get_page(request.GET.get("page"))
    return render(request, "analyzer/analysis_list.html", {"page": page, "level": level})


@login_required
def analysis_detail(request, pk):
    analysis = get_object_or_404(Analysis, pk=pk, owner=request.user)
    return render(request, "analyzer/analysis_detail.html", {"result": analysis})


@login_required
@require_POST
def analysis_renew(request, pk):
    analysis = get_object_or_404(Analysis, pk=pk, owner=request.user)
    if renew_advice(analysis):
        messages.success(request, "Gemini wrote a new plan.")
    else:
        messages.info(request, "Gemini is not available. Add a key in .env or try again later.")
    return redirect("analysis_detail", pk=analysis.pk)


@login_required
def analysis_delete(request, pk):
    analysis = get_object_or_404(Analysis, pk=pk, owner=request.user)
    if request.method == "POST":
        analysis.delete()
        messages.success(request, "Analysis deleted.")
        return redirect("analysis_list")
    return render(request, "analyzer/confirm_delete.html", {"object": analysis})


@login_required
def dashboard(request):
    return render(request, "analyzer/dashboard.html", {"stats": dashboard_stats(request.user)})
