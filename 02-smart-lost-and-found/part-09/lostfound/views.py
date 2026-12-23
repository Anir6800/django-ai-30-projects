from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ItemForm
from .models import Item


def home(request):
    steps = [
        {"title": "Report your item", "text": "Say what it is, where and when."},
        {"title": "See possible matches", "text": "Every match shows its reasons."},
        {"title": "Claim it safely", "text": "Contact is shown only after that."},
    ]
    return render(request, "lostfound/home.html", {"steps": steps})


def about(request):
    return render(request, "lostfound/about.html")


def item_list(request):
    items = Item.objects.select_related("place")
    return render(request, "lostfound/item_list.html", {"items": items})


def item_detail(request, pk):
    item = get_object_or_404(Item, pk=pk)
    return render(request, "lostfound/item_detail.html", {"item": item})


def item_create(request):
    form = ItemForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        item = form.save()
        messages.success(request, "Item added.")
        return redirect("item_detail", pk=item.pk)
    context = {"form": form, "heading": "Report an item"}
    return render(request, "lostfound/form.html", context)


def item_update(request, pk):
    item = get_object_or_404(Item, pk=pk)
    form = ItemForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Item updated.")
        return redirect("item_detail", pk=item.pk)
    return render(request, "lostfound/form.html", {"form": form, "heading": "Edit item"})


def item_delete(request, pk):
    item = get_object_or_404(Item, pk=pk)
    if request.method == "POST":
        item.delete()
        messages.success(request, "Item deleted.")
        return redirect("item_list")
    return render(request, "lostfound/confirm_delete.html", {"object": item})
