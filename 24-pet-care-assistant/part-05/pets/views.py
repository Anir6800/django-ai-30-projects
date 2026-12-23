from django.shortcuts import render


def home(request):
    steps = [
        {"title": "Add your pet", "text": "Name, kind, birthday and weight."},
        {"title": "Set reminders", "text": "Once, daily, weekly, monthly or yearly."},
        {"title": "Mark it as done", "text": "The next date is calculated for you."},
    ]
    return render(request, "pets/home.html", {"steps": steps})


def about(request):
    return render(request, "pets/about.html")
