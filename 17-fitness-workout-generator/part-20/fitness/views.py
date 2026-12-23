from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import ExerciseForm, FilterForm, LogForm, ProfileForm, SignUpForm
from .models import Exercise, Profile, WorkoutLog
from .services.planner import build_week, fits
from .services.plans import mark_done, save_plan
from .services.stats import dashboard_stats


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
    form = FilterForm(request.GET)
    exercises = form.apply(Exercise.objects.visible_to(request.user))
    page = Paginator(exercises, 6).get_page(request.GET.get("page"))
    return render(request, "fitness/exercise_list.html", {"page": page, "form": form})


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


@login_required
def profile_edit(request):
    profile = Profile.objects.filter(user=request.user).first() or Profile(user=request.user)
    form = ProfileForm(request.POST or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profile saved.")
        return redirect("profile")
    context = {"form": form, "heading": "My profile",
               "intro": "Your answers are used only to choose exercises for you."}
    return render(request, "fitness/form.html", context)


@login_required
def profile(request):
    profile = Profile.objects.filter(user=request.user).first()
    if profile is None:
        return redirect("profile_edit")
    return render(request, "fitness/profile.html", {"profile": profile})


@login_required
def planner(request):
    profile = Profile.objects.filter(user=request.user).first()
    if profile is None:
        messages.info(request, "Tell us your days, minutes and limits first.")
        return redirect("profile_edit")
    if request.method == "POST":
        return redirect("plan_detail", pk=save_plan(request.user).pk)
    exercises = list(Exercise.objects.visible_to(request.user))
    context = {
        "profile": profile,
        "week": build_week(profile, exercises),
        "fitting": sum(fits(exercise, profile) for exercise in exercises),
        "total": len(exercises),
    }
    return render(request, "fitness/planner.html", context)


@login_required
def plan_list(request):
    plans = request.user.plans.prefetch_related("logs")
    return render(request, "fitness/plan_list.html", {"plans": plans})


@login_required
def plan_detail(request, pk):
    plan = get_object_or_404(request.user.plans, pk=pk)
    context = {"plan": plan, "days": plan.days(), "efforts": WorkoutLog.EFFORTS}
    return render(request, "fitness/plan_detail.html", context)


@login_required
def plan_delete(request, pk):
    plan = get_object_or_404(request.user.plans, pk=pk)
    if request.method == "POST":
        plan.delete()
        messages.success(request, "Plan deleted.")
        return redirect("plan_list")
    return render(request, "fitness/confirm_delete.html", {"object": plan})


@require_POST
@login_required
def log_save(request, pk):
    plan = get_object_or_404(request.user.plans, pk=pk)
    form = LogForm(request.POST)
    try:
        if not form.is_valid():
            raise ValueError("Please choose how it felt.")
        log = mark_done(plan, form.cleaned_data["day"], form.cleaned_data["effort"])
    except ValueError as error:
        messages.error(request, str(error))
    else:
        note = "Next time do less or skip an exercise." if log.effort == 3 else "Now rest a little."
        messages.success(request, f"Saved. {note}")
    return redirect("plan_detail", pk=plan.pk)


@require_POST
@login_required
def log_delete(request, pk):
    log = get_object_or_404(WorkoutLog, pk=pk, plan__user=request.user)
    log.delete()
    messages.success(request, "The mark is removed.")
    return redirect("plan_detail", pk=log.plan_id)


@login_required
def dashboard(request):
    stats = dashboard_stats(request.user, timezone.localdate())
    return render(request, "fitness/dashboard.html", {"stats": stats})
