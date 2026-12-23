from django.shortcuts import render


def home(request):
    steps = [
        {"title": "Make your profile", "text": "Skills, interests and free days."},
        {"title": "Add an idea", "text": "Choose the skills it needs."},
        {"title": "Build the team", "text": "See the best matches and invite them."},
    ]
    return render(request, "teams/home.html", {"steps": steps})


def about(request):
    return render(request, "teams/about.html")
