from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import DonorForm, NeedForm, SignUpForm
from .models import Area, BloodGroup, ContactRequest, Donor, Need
from .services.ai import get_message
from .services.contact import ask_donor, matches_for
from .services.matching import match_map
from .services.stats import dashboard_stats


def home(request):
    steps = [
        {"title": "Add the need", "text": "Blood group, date and hospital."},
        {"title": "See matching donors", "text": "Nearest donors come first."},
        {"title": "Ask politely", "text": "The phone is shown only after a yes."},
    ]
    return render(request, "donors/home.html", {"steps": steps})


def about(request):
    return render(request, "donors/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("donor_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "donors/form.html", context)


@login_required
def donor_list(request):
    donors = Donor.objects.visible_to(request.user).select_related("area")
    query = request.GET.get("q", "").strip()
    group = request.GET.get("group", "")
    if query:
        donors = donors.filter(
            Q(area__name__icontains=query) | Q(area__city__icontains=query)
        )
    if group:
        donors = donors.filter(blood_group=group)
    page = Paginator(donors, 9).get_page(request.GET.get("page"))
    return render(request, "donors/donor_list.html", {
        "page": page, "query": query, "group": group, "groups": BloodGroup.values,
    })


@login_required
def donor_detail(request, pk):
    donor = get_object_or_404(Donor.objects.visible_to(request.user), pk=pk)
    return render(request, "donors/donor_detail.html", {"donor": donor})


@login_required
def donor_create(request):
    mine = Donor.objects.filter(owner=request.user).first()
    if mine:  # one account has only one donor profile
        return redirect("donor_update", pk=mine.pk)
    form = DonorForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        donor = form.save(commit=False)
        donor.owner = request.user
        donor.save()
        messages.success(request, "Donor added.")
        return redirect("donor_detail", pk=donor.pk)
    context = {"form": form, "heading": "Become a donor"}
    return render(request, "donors/form.html", context)


@login_required
def donor_update(request, pk):
    donor = get_object_or_404(Donor, pk=pk, owner=request.user)
    form = DonorForm(request.POST or None, instance=donor)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Donor updated.")
        return redirect("donor_detail", pk=donor.pk)
    context = {"form": form, "heading": "Edit donor"}
    return render(request, "donors/form.html", context)


@login_required
def donor_delete(request, pk):
    donor = get_object_or_404(Donor, pk=pk, owner=request.user)
    if request.method == "POST":
        donor.delete()
        messages.success(request, "Donor deleted.")
        return redirect("donor_list")
    return render(request, "donors/confirm_delete.html", {"object": donor})


@login_required
def need_list(request):
    return render(request, "donors/need_list.html", {"needs": request.user.needs.all()})


@login_required
def need_create(request):
    form = NeedForm(request.POST or None, initial={"needed_by": timezone.localdate()})
    if request.method == "POST" and form.is_valid():
        need = form.save(commit=False)
        need.owner = request.user
        need.save()
        return redirect("need_detail", pk=need.pk)
    areas = Area.objects.all()
    return render(request, "donors/need_form.html", {
        "form": form, "areas": areas,
        "map_data": {
            "center": [23.05, 72.56], "zoom": 11, "pick": ["id_lat", "id_lng"],
            "markers": [
                {"lat": area.lat, "lng": area.lng, "kind": "soft", "label": str(number),
                 "title": area.name, "text": area.city}
                for number, area in enumerate(areas, start=1)
            ],
        },
    })


@login_required
def need_detail(request, pk):
    need = get_object_or_404(Need, pk=pk, owner=request.user)
    if request.method == "POST":
        need.message, need.message_source = get_message(need)
        need.save()
        return redirect("need_detail", pk=need.pk)
    matches = matches_for(need)
    asked = {item.donor_id: item for item in need.requests.select_related("donor")}
    for match in matches:
        match["request"] = asked.get(match["donor"].pk)
    context = {"need": need, "matches": matches, "map_data": match_map(need, matches)}
    return render(request, "donors/need_detail.html", context)


@login_required
def need_delete(request, pk):
    need = get_object_or_404(Need, pk=pk, owner=request.user)
    if request.method == "POST":
        need.delete()
        messages.success(request, "Need deleted.")
        return redirect("need_list")
    return render(request, "donors/confirm_delete.html", {"object": need})


@login_required
@require_POST
def request_create(request, pk, donor_pk):
    need = get_object_or_404(Need, pk=pk, owner=request.user)
    for match in matches_for(need):
        if match["donor"].pk == donor_pk:
            ask_donor(need, match["donor"])
            messages.success(request, f"Request sent to {match['donor'].short_name}")
            return redirect("need_detail", pk=need.pk)
    raise Http404("This donor does not match the need")


@login_required
def request_list(request):
    sent = ContactRequest.objects.filter(need__owner=request.user)
    received = ContactRequest.objects.filter(donor__owner=request.user)
    status = request.GET.get("status", "")
    if status:
        sent = sent.filter(status=status)
    sent = sent.select_related("need", "donor")
    page = Paginator(sent, 10).get_page(request.GET.get("page"))
    return render(request, "donors/request_list.html", {
        "page": page, "status": status, "statuses": ContactRequest.Status.choices,
        "received": received.select_related("need", "donor"),
    })


@login_required
@require_POST
def request_answer(request, pk):
    waiting = ContactRequest.objects.filter(status="pending", donor__owner=request.user)
    item = get_object_or_404(waiting, pk=pk)
    accepted = request.POST.get("answer") == "yes"
    item.status = "accepted" if accepted else "declined"
    item.save()
    messages.success(request, "Your answer was saved.")
    return redirect("request_list")


@login_required
def dashboard(request):
    return render(request, "donors/dashboard.html", {"stats": dashboard_stats(request.user)})
