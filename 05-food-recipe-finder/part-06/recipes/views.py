from django.shortcuts import render


def home(request):
    steps = [
        {"title": "Tell us your diet", "text": "Set your diet and allergies once."},
        {"title": "Type your ingredients", "text": "Example: rice, onion, tomato."},
        {"title": "Start cooking", "text": "See the match and what is missing."},
    ]
    return render(request, "recipes/home.html", {"steps": steps})


def about(request):
    return render(request, "recipes/about.html")
