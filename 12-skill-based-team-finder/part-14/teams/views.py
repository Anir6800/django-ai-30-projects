from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import IdeaForm, ProfileForm, SignUpForm
from .models import Profile, ProjectIdea
from .services.ai import get_message
from .services.matcher import rank_people, score_person, suggest_team


def home(request):
    steps = [
        {"title": "Make your profile", "text": "Skills, interests and free days."},
        {"title": "Add an idea", "text": "Choose the skills it needs."},
        {"title": "Build the team", "text": "See the best matches and invite them."},
    ]
    return render(request, "teams/home.html", {"steps": steps})


def about(request):
    return render(request, "teams/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("idea_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "teams/form.html", context)


def idea_list(request):
    ideas = ProjectIdea.objects.visible_to(request.user)
    return render(request, "teams/idea_list.html", {"ideas": ideas})


def idea_detail(request, pk):
    idea = get_object_or_404(ProjectIdea.objects.visible_to(request.user), pk=pk)
    return render(request, "teams/idea_detail.html", {"idea": idea})


@login_required
def idea_create(request):
    form = IdeaForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        idea = form.save(commit=False)
        idea.owner = request.user
        idea.save()
        form.save_m2m()
        messages.success(request, "Idea added.")
        return redirect("idea_detail", pk=idea.pk)
    context = {"form": form, "heading": "Add a project idea"}
    return render(request, "teams/form.html", context)


@login_required
def idea_update(request, pk):
    idea = get_object_or_404(ProjectIdea, pk=pk, owner=request.user)
    form = IdeaForm(request.POST or None, instance=idea)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Idea updated.")
        return redirect("idea_detail", pk=idea.pk)
    context = {"form": form, "heading": "Edit project idea"}
    return render(request, "teams/form.html", context)


@login_required
def idea_delete(request, pk):
    idea = get_object_or_404(ProjectIdea, pk=pk, owner=request.user)
    if request.method == "POST":
        idea.delete()
        messages.success(request, "Idea deleted.")
        return redirect("idea_list")
    return render(request, "teams/confirm_delete.html", {"object": idea})


@login_required
def profile_edit(request):
    profile = Profile.objects.filter(user=request.user).first()
    form = ProfileForm(request.POST or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        profile = form.save(commit=False)
        profile.user = request.user
        profile.save()
        form.save_m2m()
        messages.success(request, "Profile saved.")
        return redirect("profile")
    context = {"form": form, "heading": "My profile",
               "intro": "Your contact stays hidden until you join a team with someone."}
    return render(request, "teams/form.html", context)


@login_required
def profile(request):
    profile = Profile.objects.filter(user=request.user).first()
    if profile is None:
        return redirect("profile_edit")
    return render(request, "teams/profile.html", {"profile": profile})


@login_required
def matches(request, pk):
    idea = get_object_or_404(ProjectIdea, pk=pk, owner=request.user)
    owner = Profile.objects.filter(user=request.user).first()
    if owner is None:
        messages.info(request, "Please make your profile first, so we can compare.")
        return redirect("profile_edit")
    missing = idea.missing_skills()
    people = Profile.objects.filter(is_open=True).exclude(user=request.user)
    ranked = rank_people(people.prefetch_related("skills"), owner, missing)
    team, uncovered = suggest_team(ranked, missing)
    context = {"idea": idea, "missing": sorted(missing), "matches": ranked,
               "team": team, "uncovered": uncovered}
    return render(request, "teams/matches.html", context)


@login_required
def invite(request, pk, profile_pk):
    idea = get_object_or_404(ProjectIdea, pk=pk, owner=request.user)
    owner = get_object_or_404(Profile, user=request.user)
    person = get_object_or_404(Profile.objects.exclude(user=request.user), pk=profile_pk, is_open=True)
    match = score_person(person, owner, idea.missing_skills())
    context = {"idea": idea, "person": person, "match": match}
    if request.method == "POST":
        context["message"], context["source"] = get_message(idea, match)
    return render(request, "teams/invite.html", context)
