from django.shortcuts import get_object_or_404, render

from .models import Exercise


def home(request):
    steps = [
        {"title": "Tell us your limits", "text": "Days, minutes, level and sore areas."},
        {"title": "Get a weekly plan", "text": "With warm-up and rest days."},
        {"title": "Move and note it", "text": "Stop any time. Rest is part of the plan."},
    ]
    return render(request, "fitness/home.html", {"steps": steps})


def about(request):
    return render(request, "fitness/about.html")


def exercise_list(request):
    exercises = Exercise.objects.all()
    return render(request, "fitness/exercise_list.html", {"exercises": exercises})


def exercise_detail(request, pk):
    exercise = get_object_or_404(Exercise, pk=pk)
    return render(request, "fitness/exercise_detail.html", {"exercise": exercise})
