from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ExerciseForm, SignUpForm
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


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("exercise_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "fitness/form.html", context)


def exercise_list(request):
    exercises = Exercise.objects.visible_to(request.user)
    return render(request, "fitness/exercise_list.html", {"exercises": exercises})


def exercise_detail(request, pk):
    exercise = get_object_or_404(Exercise.objects.visible_to(request.user), pk=pk)
    return render(request, "fitness/exercise_detail.html", {"exercise": exercise})


@login_required
def exercise_create(request):
    form = ExerciseForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        exercise = form.save(commit=False)
        exercise.owner = request.user
        exercise.save()
        messages.success(request, "Exercise added.")
        return redirect("exercise_detail", pk=exercise.pk)
    context = {"form": form, "heading": "Add an exercise"}
    return render(request, "fitness/form.html", context)


@login_required
def exercise_update(request, pk):
    exercise = get_object_or_404(Exercise, pk=pk, owner=request.user)
    form = ExerciseForm(request.POST or None, instance=exercise)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Exercise updated.")
        return redirect("exercise_detail", pk=exercise.pk)
    context = {"form": form, "heading": "Edit exercise"}
    return render(request, "fitness/form.html", context)


@login_required
def exercise_delete(request, pk):
    exercise = get_object_or_404(Exercise, pk=pk, owner=request.user)
    if request.method == "POST":
        exercise.delete()
        messages.success(request, "Exercise deleted.")
        return redirect("exercise_list")
    return render(request, "fitness/confirm_delete.html", {"object": exercise})
