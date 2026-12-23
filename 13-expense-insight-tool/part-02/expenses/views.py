from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>Personal Expense Insight Tool</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>See where your money goes.</p>")
