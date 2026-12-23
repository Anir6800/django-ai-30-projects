from django.shortcuts import get_object_or_404, render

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
