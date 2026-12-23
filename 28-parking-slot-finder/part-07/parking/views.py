from django.shortcuts import get_object_or_404, render

from .models import ParkingArea


def home(request):
    steps = [
        {"title": "Choose place and time", "text": "Click the map and set your time."},
        {"title": "Compare parking areas", "text": "See free slots, distance and price."},
        {"title": "Book a slot", "text": "Your slot is kept for the time you choose."},
    ]
    return render(request, "parking/home.html", {"steps": steps})


def about(request):
    return render(request, "parking/about.html")


def area_list(request):
    areas = ParkingArea.objects.all()
    return render(request, "parking/area_list.html", {"areas": areas})


def area_detail(request, pk):
    area = get_object_or_404(ParkingArea, pk=pk)
    return render(request, "parking/area_detail.html", {"area": area})
