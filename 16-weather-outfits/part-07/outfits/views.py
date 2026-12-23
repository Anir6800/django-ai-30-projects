from django.shortcuts import get_object_or_404, render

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
