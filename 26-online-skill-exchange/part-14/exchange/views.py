from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ProfileForm, SignUpForm, SkillForm
from .models import Profile, Skill
from .services.ai import get_message
from .services.matcher import find_matches, score_person


def home(request):
    steps = [
        {"title": "List your skills", "text": "What you teach and what you want."},
        {"title": "Find a partner", "text": "See who can swap both ways."},
        {"title": "Start to learn", "text": "Send a request and plan it in the chat."},
    ]
    return render(request, "exchange/home.html", {"steps": steps})


def about(request):
    return render(request, "exchange/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("skill_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "exchange/form.html", context)


def skill_list(request):
    skills = Skill.objects.visible_to(request.user)
    return render(request, "exchange/skill_list.html", {"skills": skills})


def skill_detail(request, pk):
    skill = get_object_or_404(Skill.objects.visible_to(request.user), pk=pk)
    return render(request, "exchange/skill_detail.html", {"skill": skill})


@login_required
def skill_create(request):
    form = SkillForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        skill = form.save(commit=False)
        skill.owner = request.user
        skill.save()
        messages.success(request, "Skill added. A teacher will check it soon.")
        return redirect("skill_detail", pk=skill.pk)
    context = {"form": form, "heading": "Add a skill"}
    return render(request, "exchange/form.html", context)


@login_required
def skill_update(request, pk):
    skill = get_object_or_404(Skill, pk=pk, owner=request.user, is_approved=False)
    form = SkillForm(request.POST or None, instance=skill)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Skill updated.")
        return redirect("skill_detail", pk=skill.pk)
    context = {"form": form, "heading": "Edit skill"}
    return render(request, "exchange/form.html", context)


@login_required
def skill_delete(request, pk):
    skill = get_object_or_404(Skill, pk=pk, owner=request.user, is_approved=False)
    if request.method == "POST":
        skill.delete()
        messages.success(request, "Skill deleted.")
        return redirect("skill_list")
    return render(request, "exchange/confirm_delete.html", {"object": skill})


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
               "intro": "Tick what you can teach and what you want to learn."}
    return render(request, "exchange/form.html", context)


@login_required
def profile(request):
    profile = Profile.objects.filter(user=request.user).first()
    if profile is None:
        return redirect("profile_edit")
    return render(request, "exchange/profile.html", {"profile": profile})


def open_people(user):
    """Profiles that other students agreed to show."""
    people = Profile.objects.filter(is_open=True).exclude(user=user)
    return people.prefetch_related("teaches", "learns")


@login_required
def match_list(request):
    me = Profile.objects.filter(user=request.user).first()
    if me is None:
        messages.info(request, "Please make your profile first, so we can compare.")
        return redirect("profile_edit")
    matches = find_matches(me, open_people(request.user))
    return render(request, "exchange/match_list.html", {"me": me, "matches": matches})


@login_required
def request_create(request, pk):
    me = get_object_or_404(Profile, user=request.user)
    person = get_object_or_404(open_people(request.user), pk=pk)
    match = score_person(me, person)
    context = {"person": person, "match": match}
    if request.method == "POST":
        context["message"], context["source"] = get_message(match)
    return render(request, "exchange/request_form.html", context)
