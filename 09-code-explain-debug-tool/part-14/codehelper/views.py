from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CheckForm, SignUpForm, SnippetForm
from .models import Snippet
from .services.ai import get_explanation
from .services.checker import check_code, health_score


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
    context = {"snippets": Snippet.objects.visible_to(request.user)}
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
    context = {"form": form}
    if request.method == "POST" and form.is_valid():
        snippet = form.cleaned_data["snippet"]
        tree, problems = check_code(snippet.code)
        explanation, source = get_explanation(snippet.code, tree, problems)
        context["result"] = {
            "snippet": snippet, "code": snippet.code, "problems": problems,
            "score": health_score(problems), "explanation": explanation, "source": source,
        }
    return render(request, "codehelper/check.html", context)
