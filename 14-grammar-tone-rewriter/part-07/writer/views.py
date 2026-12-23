from django.shortcuts import get_object_or_404, render

from .models import Draft


def home(request):
    steps = [
        {"title": "Write a draft", "text": "An email, a message or a paragraph."},
        {"title": "Choose a tone", "text": "Formal, friendly or simple."},
        {"title": "See every change", "text": "Old words are red, new words green."},
    ]
    return render(request, "writer/home.html", {"steps": steps})


def about(request):
    return render(request, "writer/about.html")


def draft_list(request):
    context = {"drafts": Draft.objects.all()}
    return render(request, "writer/draft_list.html", context)


def draft_detail(request, pk):
    draft = get_object_or_404(Draft, pk=pk)
    return render(request, "writer/draft_detail.html", {"draft": draft})
