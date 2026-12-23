from django.shortcuts import render


def home(request):
    steps = ["Make your profile", "Add an idea", "Invite matching students"]
    return render(request, "teams/home.html", {"steps": steps})


def about(request):
    return render(request, "teams/about.html")
