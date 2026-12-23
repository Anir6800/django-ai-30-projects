from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CheckForm, SignUpForm, SnippetForm
from .models import Report, Snippet
from .services.reports import run_report
from .services.stats import dashboard_stats


def home(request):
    steps = [
        {"title": "Paste your code", "text": "Short Python programs work best."},
        {"title": "Run the check", "text": "The app reads it, but never runs it."},
        {"title": "Fix and learn", "text": "Get line numbers, reasons and fixes."},
    ]
    return render(request, "codehelper/home.html", {"steps": steps})


def about(request):
    return render(request, "codehelper/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("snippet_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "codehelper/form.html", context)


def snippet_list(request):
    snippets = Snippet.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    if query:
        snippets = snippets.filter(
            Q(title__icontains=query)
            | Q(goal__icontains=query)
            | Q(code__icontains=query)
        )
    page = Paginator(snippets, 4).get_page(request.GET.get("page"))
    context = {"page": page, "query": query}
    return render(request, "codehelper/snippet_list.html", context)


def snippet_detail(request, pk):
    snippet = get_object_or_404(Snippet.objects.visible_to(request.user), pk=pk)
    return render(request, "codehelper/snippet_detail.html", {"snippet": snippet})


@login_required
def snippet_create(request):
    form = SnippetForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        snippet = form.save(commit=False)
        snippet.owner = request.user
        snippet.save()
        messages.success(request, "Snippet added.")
        return redirect("snippet_detail", pk=snippet.pk)
    context = {"form": form, "heading": "Add a snippet"}
    return render(request, "codehelper/snippet_form.html", context)


@login_required
def snippet_update(request, pk):
    snippet = get_object_or_404(Snippet, pk=pk, owner=request.user)
    form = SnippetForm(request.POST or None, instance=snippet)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Snippet updated.")
        return redirect("snippet_detail", pk=snippet.pk)
    context = {"form": form, "heading": "Edit snippet"}
    return render(request, "codehelper/snippet_form.html", context)


@login_required
def snippet_delete(request, pk):
    snippet = get_object_or_404(Snippet, pk=pk, owner=request.user)
    if request.method == "POST":
        snippet.delete()
        messages.success(request, "Snippet deleted.")
        return redirect("snippet_list")
    return render(request, "codehelper/confirm_delete.html", {"object": snippet})


@login_required
def check_snippet(request):
    form = CheckForm(request.POST or None, user=request.user, initial=request.GET)
    if request.method == "POST" and form.is_valid():
        report = run_report(request.user, form.cleaned_data["snippet"])
        return redirect("report_detail", pk=report.pk)
    return render(request, "codehelper/check.html", {"form": form})


@login_required
def report_list(request):
    reports = request.user.reports.select_related("snippet")
    level = request.GET.get("level", "")
    if level == "low":
        reports = reports.filter(score__lt=60)
    elif level == "medium":
        reports = reports.filter(score__gte=60, score__lt=100)
    elif level == "high":
        reports = reports.filter(score=100)
    page = Paginator(reports, 10).get_page(request.GET.get("page"))
    context = {"page": page, "level": level}
    return render(request, "codehelper/report_list.html", context)


@login_required
def report_detail(request, pk):
    report = get_object_or_404(Report, pk=pk, owner=request.user)
    return render(request, "codehelper/report_detail.html", {"result": report})


@login_required
def report_delete(request, pk):
    report = get_object_or_404(Report, pk=pk, owner=request.user)
    if request.method == "POST":
        report.delete()
        messages.success(request, "Report deleted.")
        return redirect("report_list")
    return render(request, "codehelper/confirm_delete.html", {"object": report})


@login_required
def dashboard(request):
    return render(request, "codehelper/dashboard.html", {"stats": dashboard_stats(request.user)})
