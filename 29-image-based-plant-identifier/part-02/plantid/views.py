from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>Image-Based Plant Identifier</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Find the name of a plant from its leaf.</p>")
