from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>Image Caption and Hashtag Maker</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Find the right words for a photo.</p>")
