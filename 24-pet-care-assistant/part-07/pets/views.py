from django.shortcuts import get_object_or_404, render

from .models import Pet


def home(request):
    steps = [
        {"title": "Add your pet", "text": "Name, kind, birthday and weight."},
        {"title": "Set reminders", "text": "Once, daily, weekly, monthly or yearly."},
        {"title": "Mark it as done", "text": "The next date is calculated for you."},
    ]
    return render(request, "pets/home.html", {"steps": steps})


def about(request):
    return render(request, "pets/about.html")


def pet_list(request):
    pets = Pet.objects.all()
    return render(request, "pets/pet_list.html", {"pets": pets})


def pet_detail(request, pk):
    pet = get_object_or_404(Pet, pk=pk)
    return render(request, "pets/pet_detail.html", {"pet": pet})
