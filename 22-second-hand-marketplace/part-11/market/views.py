from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ProductForm, SignUpForm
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


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("product_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "market/form.html", context)


def product_list(request):
    products = Product.objects.select_related("category", "owner")
    return render(request, "market/product_list.html", {"products": products})


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, "market/product_detail.html", {"product": product})


@login_required
def product_create(request):
    form = ProductForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        product = form.save(commit=False)
        product.owner = request.user
        product.save()
        messages.success(request, "Product added.")
        return redirect("product_detail", pk=product.pk)
    context = {"form": form, "heading": "Add a product"}
    return render(request, "market/form.html", context)


@login_required
def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk, owner=request.user)
    form = ProductForm(request.POST or None, instance=product)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Product updated.")
        return redirect("product_detail", pk=product.pk)
    context = {"form": form, "heading": "Edit product"}
    return render(request, "market/form.html", context)


@login_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk, owner=request.user)
    if request.method == "POST":
        product.delete()
        messages.success(request, "Product deleted.")
        return redirect("product_list")
    return render(request, "market/confirm_delete.html", {"object": product})


@login_required
def my_products(request):
    products = request.user.products.select_related("category", "owner")
    context = {"products": products, "heading": "My products"}
    return render(request, "market/product_list.html", context)
