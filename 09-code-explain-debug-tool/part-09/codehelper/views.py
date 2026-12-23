from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import SnippetForm
from .models import Snippet


def home(request):
    steps = [
        {"title": "Paste your code", "text": "Short Python programs work best."},
        {"title": "Run the check", "text": "The app reads it, but never runs it."},
        {"title": "Fix and learn", "text": "Get line numbers, reasons and fixes."},
    ]
    return render(request, "codehelper/home.html", {"steps": steps})


def about(request):
    return render(request, "codehelper/about.html")


def snippet_list(request):
    context = {"snippets": Snippet.objects.all()}
    return render(request, "codehelper/snippet_list.html", context)


def snippet_detail(request, pk):
    snippet = get_object_or_404(Snippet, pk=pk)
    return render(request, "codehelper/snippet_detail.html", {"snippet": snippet})


def snippet_create(request):
    form = SnippetForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        snippet = form.save()
        messages.success(request, "Snippet added.")
        return redirect("snippet_detail", pk=snippet.pk)
    context = {"form": form, "heading": "Add a snippet"}
    return render(request, "codehelper/form.html", context)


def snippet_update(request, pk):
    snippet = get_object_or_404(Snippet, pk=pk)
    form = SnippetForm(request.POST or None, instance=snippet)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Snippet updated.")
        return redirect("snippet_detail", pk=snippet.pk)
    context = {"form": form, "heading": "Edit snippet"}
    return render(request, "codehelper/form.html", context)


def snippet_delete(request, pk):
    snippet = get_object_or_404(Snippet, pk=pk)
    if request.method == "POST":
        snippet.delete()
        messages.success(request, "Snippet deleted.")
        return redirect("snippet_list")
    return render(request, "codehelper/confirm_delete.html", {"object": snippet})
