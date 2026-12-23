from django.shortcuts import render


def home(request):
    steps = [
        {"title": "Write a draft", "text": "An email, a message or a paragraph."},
        {"title": "Choose a tone", "text": "Formal, friendly or simple."},
        {"title": "See every change", "text": "Old words are red, new words green."},
    ]
    return render(request, "writer/home.html", {"steps": steps})


def about(request):
    return render(request, "writer/about.html")
