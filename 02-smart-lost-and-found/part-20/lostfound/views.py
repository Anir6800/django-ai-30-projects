from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ClaimForm, ItemForm, MessageForm, SignUpForm
from .models import CATEGORIES, KINDS, Claim, Item
from .services.ai import describe_photo
from .services.claims import make_claim
from .services.matcher import find_matches
from .services.stats import dashboard_stats


def home(request):
    steps = [
        {"title": "Report your item", "text": "Say what it is, where and when."},
        {"title": "See possible matches", "text": "Every match shows its reasons."},
        {"title": "Claim it safely", "text": "Contact is shown only after that."},
    ]
    return render(request, "lostfound/home.html", {"steps": steps})


def about(request):
    return render(request, "lostfound/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("item_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "lostfound/form.html", context)


def item_list(request):
    items = Item.objects.filter(returned=False).select_related("place", "owner")
    query = request.GET.get("q", "").strip()
    kind = request.GET.get("kind", "")
    category = request.GET.get("category", "")
    if query:
        items = items.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(place__name__icontains=query)
        )
    if kind:
        items = items.filter(kind=kind)
    if category:
        items = items.filter(category=category)
    context = {
        "page": Paginator(items, 6).get_page(request.GET.get("page")),
        "query": query, "kind": kind, "category": category,
        "kinds": KINDS, "categories": CATEGORIES,
    }
    return render(request, "lostfound/item_list.html", context)


def item_detail(request, pk):
    item = get_object_or_404(Item, pk=pk)
    context = {"item": item, "show_contact": item.contact_visible_to(request.user)}
    return render(request, "lostfound/item_detail.html", context)


@login_required
def item_create(request):
    form = ItemForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        item = form.save(commit=False)
        item.owner = request.user
        item.save()
        messages.success(request, "Item added.")
        return redirect("item_detail", pk=item.pk)
    context = {"form": form, "heading": "Report an item"}
    return render(request, "lostfound/form.html", context)


@login_required
def item_update(request, pk):
    item = get_object_or_404(Item, pk=pk, owner=request.user)
    old_photo = item.photo.name
    form = ItemForm(request.POST or None, request.FILES or None, instance=item)
    if request.method == "POST" and form.is_valid():
        form.save()
        if old_photo and old_photo != item.photo.name:
            item.photo.storage.delete(old_photo)  # remove the replaced file
        messages.success(request, "Item updated.")
        return redirect("item_detail", pk=item.pk)
    return render(request, "lostfound/form.html", {"form": form, "heading": "Edit item"})


@login_required
def item_delete(request, pk):
    item = get_object_or_404(Item, pk=pk, owner=request.user)
    if request.method == "POST":
        if item.photo:
            item.photo.delete(save=False)  # remove the file from the disk too
        item.delete()
        messages.success(request, "Item deleted.")
        return redirect("item_list")
    return render(request, "lostfound/confirm_delete.html", {"object": item})


def send_photo(photo):
    """Sends a saved photo to the browser."""
    try:
        return FileResponse(photo.open("rb"), content_type="image/jpeg")
    except (FileNotFoundError, ValueError):  # the file is missing or was never added
        raise Http404


@login_required
def item_photo(request, pk):
    return send_photo(get_object_or_404(Item, pk=pk).photo)


@login_required
def item_matches(request, pk):
    item = get_object_or_404(Item, pk=pk, owner=request.user)
    others = Item.objects.filter(returned=False).exclude(owner=request.user).select_related("place")
    context = {"item": item, "matches": find_matches(item, others)[:5]}
    return render(request, "lostfound/matches.html", context)


@login_required
@require_POST
def item_describe(request, pk):
    item = get_object_or_404(Item, pk=pk, owner=request.user)
    if not item.photo:
        messages.error(request, "Add a photo first.")
        return redirect("item_update", pk=item.pk)
    details, source = describe_photo(item)
    # The form is filled with the suggestion. Nothing is saved until the user presses Save.
    form = ItemForm(instance=item, initial=details)
    context = {"form": form, "item": item, "source": source}
    return render(request, "lostfound/describe.html", context)


@login_required
@require_POST
def item_returned(request, pk):
    item = get_object_or_404(Item, pk=pk, owner=request.user)
    item.returned = True
    item.save(update_fields=["returned"])
    messages.success(request, "Great! The item is marked as returned.")
    return redirect("item_detail", pk=item.pk)


@login_required
def claim_create(request, pk):
    items = Item.objects.filter(returned=False, owner__isnull=False).exclude(owner=request.user)
    item = get_object_or_404(items, pk=pk)
    old_claim = item.claims.filter(claimant=request.user).first()
    if old_claim:
        return redirect("claim_detail", pk=old_claim.pk)
    form = ClaimForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        claim = make_claim(request.user, item, form.cleaned_data["message"])
        messages.success(request, "Your message was sent.")
        return redirect("claim_detail", pk=claim.pk)
    context = {"form": form, "heading": f"Contact about: {item.title}", "button": "Send"}
    return render(request, "lostfound/form.html", context)


@login_required
def claim_list(request):
    claims = Claim.objects.for_user(request.user).select_related("item", "claimant")
    status = request.GET.get("status", "")
    if status:
        claims = claims.filter(status=status)
    page = Paginator(claims, 10).get_page(request.GET.get("page"))
    context = {"page": page, "status": status, "statuses": Claim.STATUSES}
    return render(request, "lostfound/claim_list.html", context)


@login_required
def claim_detail(request, pk):
    claim = get_object_or_404(Claim.objects.for_user(request.user), pk=pk)
    form = MessageForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.instance.claim = claim
        form.instance.sender = request.user
        form.save()
        return redirect("claim_detail", pk=claim.pk)
    context = {"claim": claim, "item": claim.item, "form": form,
               "show_contact": claim.item.contact_visible_to(request.user)}
    return render(request, "lostfound/claim_detail.html", context)


@login_required
@require_POST
def claim_answer(request, pk):
    claim = get_object_or_404(Claim, pk=pk, item__owner=request.user, status="pending")
    claim.status = "accepted" if request.POST.get("answer") == "accept" else "rejected"
    claim.save(update_fields=["status"])
    messages.success(request, f"The claim is {claim.status}.")
    return redirect("claim_detail", pk=claim.pk)


@login_required
def dashboard(request):
    return render(request, "lostfound/dashboard.html", {"stats": dashboard_stats(request.user)})
