from django.shortcuts import get_object_or_404, render

from .models import Disease


def home(request):
    steps = [
        {"title": "Upload a leaf photo", "text": "One clear leaf, close to the camera."},
        {"title": "Check the colours", "text": "It looks for yellow, brown and white."},
        {"title": "See what is possible", "text": "Read the signs and care tips."},
    ]
    return render(request, "plantcare/home.html", {"steps": steps})


def about(request):
    return render(request, "plantcare/about.html")


def disease_list(request):
    diseases = Disease.objects.select_related("crop")
    return render(request, "plantcare/disease_list.html", {"diseases": diseases})


def disease_detail(request, pk):
    disease = get_object_or_404(Disease, pk=pk)
    return render(request, "plantcare/disease_detail.html", {"disease": disease})
