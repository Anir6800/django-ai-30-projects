from django.shortcuts import render


def home(request):
    steps = [
        {"title": "Tell us your limits", "text": "Days, minutes, level and sore areas."},
        {"title": "Get a weekly plan", "text": "With warm-up and rest days."},
        {"title": "Move and note it", "text": "Stop any time. Rest is part of the plan."},
    ]
    return render(request, "fitness/home.html", {"steps": steps})


def about(request):
    return render(request, "fitness/about.html")
