from django.shortcuts import render


def home(request):
    steps = ["Choose a phrase", "Listen and speak", "See which words to practise"]
    return render(request, "speaking/home.html", {"steps": steps})


def about(request):
    return render(request, "speaking/about.html")
