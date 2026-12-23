from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>Second-Hand Product Marketplace</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Buy and sell used things at a fair price.</p>")
