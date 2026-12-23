from django.shortcuts import get_object_or_404, render

from .models import Product


def home(request):
    steps = [
        {"title": "Add your item", "text": "Photos, price and condition."},
        {"title": "Check the price", "text": "See what similar items cost."},
        {"title": "Agree with an offer", "text": "Offer, counter-offer, accept."},
    ]
    return render(request, "market/home.html", {"steps": steps})


def about(request):
    return render(request, "market/about.html")


def product_list(request):
    products = Product.objects.select_related("category")
    return render(request, "market/product_list.html", {"products": products})


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, "market/product_detail.html", {"product": product})
