from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import SkillForm, SignUpForm
from .models import Skill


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
    skills = Skill.objects.all()
    return render(request, "exchange/skill_list.html", {"skills": skills})


def skill_detail(request, pk):
    skill = get_object_or_404(Skill, pk=pk)
    return render(request, "exchange/skill_detail.html", {"skill": skill})


@login_required
def skill_create(request):
    form = SkillForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        skill = form.save()
        messages.success(request, "Skill added.")
        return redirect("skill_detail", pk=skill.pk)
    context = {"form": form, "heading": "Add a skill"}
    return render(request, "exchange/form.html", context)


@login_required
def skill_update(request, pk):
    skill = get_object_or_404(Skill, pk=pk)
    form = SkillForm(request.POST or None, instance=skill)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Skill updated.")
        return redirect("skill_detail", pk=skill.pk)
    context = {"form": form, "heading": "Edit skill"}
    return render(request, "exchange/form.html", context)


@login_required
def skill_delete(request, pk):
    skill = get_object_or_404(Skill, pk=pk)
    if request.method == "POST":
        skill.delete()
        messages.success(request, "Skill deleted.")
        return redirect("skill_list")
    return render(request, "exchange/confirm_delete.html", {"object": skill})
