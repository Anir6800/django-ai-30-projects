from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>Plant Disease Identifier</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Look for signs of disease on a leaf.</p>")
