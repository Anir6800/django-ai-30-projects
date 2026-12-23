from django.shortcuts import render


def home(request):
    steps = ["Tell us your diet", "Type your ingredients", "See matching recipes"]
    return render(request, "recipes/home.html", {"steps": steps})


def about(request):
    return render(request, "recipes/about.html")
