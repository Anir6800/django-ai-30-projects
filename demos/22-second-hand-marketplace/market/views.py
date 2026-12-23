from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import OfferForm, PhotoForm, ProductForm, SignUpForm
from .models import CONDITIONS, Category, Offer, Product, ProductPhoto
from .services import offers as offer_rules
from .services.ai import write_description
from .services.fair_price import fair_price
from .services.stats import dashboard_stats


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
    products = Product.objects.select_related("category", "owner").prefetch_related("photos")
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    condition = request.GET.get("condition", "")
    max_price = request.GET.get("max_price", "")
    sort = request.GET.get("sort", "")
    products = products.exclude(status="sold")
    if query:
        products = products.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(area__icontains=query)
        )
    if category.isdecimal():
        products = products.filter(category_id=category)
    if condition:
        products = products.filter(condition=condition)
    if max_price.isdecimal():
        products = products.filter(price__lte=max_price)
    if sort == "price":
        products = products.order_by("price", "id")
    context = {
        "page": Paginator(products, 9).get_page(request.GET.get("page")),
        "query": query, "category": category, "condition": condition,
        "max_price": max_price, "sort": sort,
        "categories": Category.objects.all(), "conditions": CONDITIONS, "show_filters": True,
    }
    return render(request, "market/product_list.html", context)


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    similar = product.similar().select_related("category", "owner").prefetch_related("photos")
    context = {"product": product, "fair": fair_price(product, similar), "similar": similar[:3],
               "in_compare": product.pk in request.session.get("compare", [])}
    return render(request, "market/product_detail.html", context)


@login_required
def product_create(request):
    form = ProductForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        product = form.save(commit=False)
        product.owner = request.user
        product.save()
        messages.success(request, "Product added. Now add some photos.")
        return redirect("product_photos", pk=product.pk)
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
    if product.status == "reserved":
        messages.error(request, "This product is reserved for a buyer. Close the offer first.")
        return redirect("product_detail", pk=product.pk)
    if request.method == "POST":
        for photo in product.photos.all():
            photo.photo.delete(save=False)  # remove the files from the disk too
        product.delete()
        messages.success(request, "Product deleted.")
        return redirect("product_list")
    return render(request, "market/confirm_delete.html", {"object": product})


@login_required
def my_products(request):
    products = request.user.products.select_related("category", "owner").prefetch_related("photos")
    page = Paginator(products, 9).get_page(request.GET.get("page"))
    context = {"page": page, "heading": "My products"}
    return render(request, "market/product_list.html", context)


def send_photo(photo):
    """Sends a saved photo to the browser."""
    try:
        return FileResponse(photo.open("rb"), content_type="image/jpeg")
    except (FileNotFoundError, ValueError):  # the file is missing or was never added
        raise Http404


def photo_file(request, pk):
    """Product photos are public, but the media folder is not."""
    return send_photo(get_object_or_404(ProductPhoto, pk=pk).photo)


@login_required
def product_photos(request, pk):
    product = get_object_or_404(Product, pk=pk, owner=request.user)
    new_photo = ProductPhoto(product=product)
    form = PhotoForm(request.POST or None, request.FILES or None, instance=new_photo)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Photo added.")
        return redirect("product_photos", pk=product.pk)
    context = {"product": product, "form": form}
    return render(request, "market/product_photos.html", context)


@login_required
def photo_delete(request, pk):
    photo = get_object_or_404(ProductPhoto, pk=pk, product__owner=request.user)
    if request.method == "POST":
        photo.photo.delete(save=False)
        photo.delete()
        messages.success(request, "Photo deleted.")
        return redirect("product_photos", pk=photo.product_id)
    return render(request, "market/confirm_delete.html", {"object": photo})


@require_POST
def compare_change(request, pk):
    """Adds a product to the compare list, or removes it. The list lives in the session."""
    product = get_object_or_404(Product, pk=pk)
    chosen = request.session.get("compare", [])
    if product.pk in chosen:
        chosen.remove(product.pk)
    elif len(chosen) < 3:
        chosen.append(product.pk)
    else:
        messages.error(request, "You can compare 3 products. Remove one first.")
    request.session["compare"] = chosen
    return redirect("compare")


def compare(request):
    chosen = request.session.get("compare", [])
    products = Product.objects.filter(pk__in=chosen).select_related("category")
    rows = [(product, fair_price(product, product.similar())) for product in products]
    return render(request, "market/compare.html", {"rows": rows})


@login_required
@require_POST
def product_describe(request, pk):
    """Shows a new description in the edit form. Nothing is saved yet."""
    product = get_object_or_404(Product, pk=pk, owner=request.user)
    text, source = write_description(product)
    form = ProductForm(instance=product, initial={"description": text})
    context = {"product": product, "form": form, "source": source}
    return render(request, "market/describe.html", context)


@login_required
def offer_create(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = OfferForm(request.POST or None, initial={"amount": product.price})
    if request.method == "POST" and form.is_valid():
        try:
            offer = offer_rules.make_offer(request.user, product, form.cleaned_data["amount"])
            return redirect("offer_detail", pk=offer.pk)
        except offer_rules.OfferError as error:
            form.add_error("amount", str(error))
    context = {"form": form, "heading": f"Offer for: {product.title}", "button": "Send offer"}
    return render(request, "market/form.html", context)


@login_required
def offer_list(request):
    offers = Offer.objects.for_user(request.user).select_related("product__owner", "buyer")
    status = request.GET.get("status", "")
    if status:
        offers = offers.filter(status=status)
    page = Paginator(offers, 10).get_page(request.GET.get("page"))
    context = {"page": page, "status": status, "statuses": Offer.STATUSES}
    return render(request, "market/offer_list.html", context)


@login_required
def offer_detail(request, pk):
    offer = get_object_or_404(Offer.objects.for_user(request.user), pk=pk)
    context = {
        "offer": offer, "product": offer.product, "form": OfferForm(),
        "my_turn": offer.status == "open" and offer.next_person() == request.user,
        "show_contact": offer.status in ("accepted", "paid"),
    }
    return render(request, "market/offer_detail.html", context)


@login_required
@require_POST
def offer_answer(request, pk):
    """The buttons Accept, Close and Send new price on the offer page."""
    offer = get_object_or_404(Offer.objects.for_user(request.user), pk=pk)
    action = request.POST.get("action")
    form = OfferForm(request.POST)
    try:
        if action == "accept":
            offer_rules.accept(offer, request.user)
        elif action == "close":
            offer_rules.close(offer, request.user)
        elif form.is_valid():
            offer_rules.counter(offer, request.user, form.cleaned_data["amount"])
        else:
            messages.error(request, "Please write a price in rupees.")
    except offer_rules.OfferError as error:
        messages.error(request, str(error))
    return redirect("offer_detail", pk=offer.pk)


@login_required
def offer_pay(request, pk):
    offer = get_object_or_404(Offer, pk=pk, buyer=request.user, status="accepted")
    if request.method == "POST":
        offer_rules.pretend_pay(offer, request.user)
        messages.success(request, "Practice payment done. No real money was moved.")
        return redirect("offer_detail", pk=offer.pk)
    return render(request, "market/offer_pay.html", {"offer": offer})


@login_required
def dashboard(request):
    return render(request, "market/dashboard.html", {"stats": dashboard_stats(request.user)})
