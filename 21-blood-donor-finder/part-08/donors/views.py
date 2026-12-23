from django.shortcuts import get_object_or_404, redirect, render

from .forms import DonorForm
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


def donor_create(request):
    form = DonorForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        donor = form.save()
        return redirect("donor_detail", pk=donor.pk)
    context = {"form": form, "heading": "Become a donor"}
    return render(request, "donors/form.html", context)
