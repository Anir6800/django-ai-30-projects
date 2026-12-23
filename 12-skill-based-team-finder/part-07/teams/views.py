from django.shortcuts import get_object_or_404, render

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
