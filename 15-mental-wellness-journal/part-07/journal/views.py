from django.shortcuts import get_object_or_404, render

from .models import Entry


def home(request):
    steps = [
        {"title": "Check in", "text": "Choose your mood and write a few lines."},
        {"title": "Keep it private", "text": "Only you can open it. A PIN is optional."},
        {"title": "Notice patterns", "text": "See which words appear on better days."},
    ]
    return render(request, "journal/home.html", {"steps": steps})


def about(request):
    return render(request, "journal/about.html")


def entry_list(request):
    entries = Entry.objects.all()
    return render(request, "journal/entry_list.html", {"entries": entries})


def entry_detail(request, pk):
    entry = get_object_or_404(Entry, pk=pk)
    return render(request, "journal/entry_detail.html", {"entry": entry})
