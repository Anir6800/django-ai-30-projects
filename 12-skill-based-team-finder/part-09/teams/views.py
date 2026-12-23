from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import IdeaForm
from .models import ProjectIdea


def home(request):
    steps = [
        {"title": "Make your profile", "text": "Skills, interests and free days."},
        {"title": "Add an idea", "text": "Choose the skills it needs."},
        {"title": "Build the team", "text": "See the best matches and invite them."},
    ]
    return render(request, "teams/home.html", {"steps": steps})


def about(request):
    return render(request, "teams/about.html")


def idea_list(request):
    ideas = ProjectIdea.objects.all()
    return render(request, "teams/idea_list.html", {"ideas": ideas})


def idea_detail(request, pk):
    idea = get_object_or_404(ProjectIdea, pk=pk)
    return render(request, "teams/idea_detail.html", {"idea": idea})


def idea_create(request):
    form = IdeaForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        idea = form.save()
        messages.success(request, "Idea added.")
        return redirect("idea_detail", pk=idea.pk)
    context = {"form": form, "heading": "Add a project idea"}
    return render(request, "teams/form.html", context)


def idea_update(request, pk):
    idea = get_object_or_404(ProjectIdea, pk=pk)
    form = IdeaForm(request.POST or None, instance=idea)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Idea updated.")
        return redirect("idea_detail", pk=idea.pk)
    context = {"form": form, "heading": "Edit project idea"}
    return render(request, "teams/form.html", context)


def idea_delete(request, pk):
    idea = get_object_or_404(ProjectIdea, pk=pk)
    if request.method == "POST":
        idea.delete()
        messages.success(request, "Idea deleted.")
        return redirect("idea_list")
    return render(request, "teams/confirm_delete.html", {"object": idea})
