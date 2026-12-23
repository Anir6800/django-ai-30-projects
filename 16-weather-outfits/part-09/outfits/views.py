from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ItemForm
from .models import ClothingItem


def home(request):
    steps = [
        {"title": "Add your clothes", "text": "Type, colour and warmth."},
        {"title": "Choose city and occasion", "text": "Office, college, party or more."},
        {"title": "Get outfits", "text": "See a score and the reasons."},
    ]
    return render(request, "outfits/home.html", {"steps": steps})


def about(request):
    return render(request, "outfits/about.html")


def item_list(request):
    items = ClothingItem.objects.all()
    return render(request, "outfits/item_list.html", {"items": items})


def item_detail(request, pk):
    item = get_object_or_404(ClothingItem, pk=pk)
    return render(request, "outfits/item_detail.html", {"item": item})


def item_create(request):
    form = ItemForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        item = form.save()
        messages.success(request, "Item added.")
        return redirect("item_detail", pk=item.pk)
    context = {"form": form, "heading": "Add an item"}
    return render(request, "outfits/form.html", context)


def item_update(request, pk):
    item = get_object_or_404(ClothingItem, pk=pk)
    form = ItemForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Item updated.")
        return redirect("item_detail", pk=item.pk)
    return render(request, "outfits/form.html", {"form": form, "heading": "Edit item"})


def item_delete(request, pk):
    item = get_object_or_404(ClothingItem, pk=pk)
    if request.method == "POST":
        item.delete()
        messages.success(request, "Item deleted.")
        return redirect("item_list")
    return render(request, "outfits/confirm_delete.html", {"object": item})
