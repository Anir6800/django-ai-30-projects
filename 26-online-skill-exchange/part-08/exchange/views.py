from django.shortcuts import get_object_or_404, redirect, render

from .forms import SkillForm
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


def skill_list(request):
    skills = Skill.objects.all()
    return render(request, "exchange/skill_list.html", {"skills": skills})


def skill_detail(request, pk):
    skill = get_object_or_404(Skill, pk=pk)
    return render(request, "exchange/skill_detail.html", {"skill": skill})


def skill_create(request):
    form = SkillForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        skill = form.save()
        return redirect("skill_detail", pk=skill.pk)
    context = {"form": form, "heading": "Add a skill"}
    return render(request, "exchange/form.html", context)
