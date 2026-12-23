from django.shortcuts import get_object_or_404, render

from .models import Donor


def home(request):
    steps = [
        {"title": "Add the need", "text": "Blood group, date and hospital."},
        {"title": "See matching donors", "text": "Nearest donors come first."},
        {"title": "Ask politely", "text": "The phone is shown only after a yes."},
    ]
    return render(request, "donors/home.html", {"steps": steps})


def about(request):
    return render(request, "donors/about.html")


def donor_list(request):
    donors = Donor.objects.all()
    return render(request, "donors/donor_list.html", {"donors": donors})


def donor_detail(request, pk):
    donor = get_object_or_404(Donor, pk=pk)
    return render(request, "donors/donor_detail.html", {"donor": donor})
