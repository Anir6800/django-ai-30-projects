from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ItemForm, SignUpForm
from .models import Item
from .services.ai import describe_photo
from .services.matcher import find_matches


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
    items = Item.objects.select_related("place", "owner")
    return render(request, "lostfound/item_list.html", {"items": items})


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
    others = Item.objects.exclude(owner=request.user).select_related("place")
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
